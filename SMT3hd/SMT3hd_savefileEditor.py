# LIBRARIES
##################################################

import binascii
import pandas as pd
import struct

# VARIABLES
##################################################

pth = r'./data' # datafolder path

num_saveFiles = 1 # savefile slot number to be modified

# CONSTANTS
##################################################

num_saveStart = 0xA7E + 85062 * min(num_saveFiles - 1, 0) # first byte of savefile (handles first as 0 or 1)

# Items (Combat, Encounter, Gems, Helings, Incenses)
dct_items = {
# COMBAT
    'Attack Mirror' : 4435 # Repels Physical attacks once next turn - party
    ,'Dekaja Rock' : 4436 # Negates all -kaja effects - all foes
    ,'Magic Mirror' : 4434 # Repels Fire/Ice/Elec/Force attacks once next turn - party
    ,'Mabufu Rock' : 4422 # Moderate Ice damage to all foes - all foes
    ,'Megido Rock' : 4427 # Medium Almighty damage - all foes
    ,'Megidola Rock' : 4428 # High Almighty damage - all foes
    ,'Maragi Rock' : 4421 # Moderate Fire damage to all foes - all foes
    ,'Mazan Rock' : 4424 # Moderate Force damage to all foes - all foes
    ,'Mazio Rock' : 4423 # Moderate Elec damage to all foes - all foes
    ,'Smoke Ball' : 4456 # Escape from most battles without fail
    ,'Tetraja Rock' : 4437 # Repels Expel/Death attacks once next turn - party

# ENCOUNTER
    ,'Float Ball' : 4454 # Negates floor damage untitl Kagutsuchi
    ,'Light Ball' : 4455 # Lights up dark areas until Kagutsuchi
    ,'Repulse Bell' : 4452 # Prevent random encounter until Kagutsuchi

# EXP
    ,'Thick grimoire' : 4490 # Earn the EXP needed to level up

# GEMS
    ,'Agate' : 4504
    ,'Amethyst' : 4503
    ,'Aquamarine' : 4511
    ,'Coral' : 4510
    ,'Diamond' : 4496
    ,'Emerald' : 4499
    ,'Garnet' : 4506
    ,'Jade' : 4501
    ,'Onyx' : 4508
    ,'Opal' : 4502
    ,'Pearl' : 4497
    ,'Ruby' : 4500
    ,'Sapphire' : 4498
    ,'Turquoise' : 4505

# HEALING
    ,'Balm of Rising' : 4414 # Revives with full HP - 1 ally
    ,'Bead' : 4404 # Full HP - 1 ally
    ,'Bead Chain' : 4405 # Full HP - party
    ,'Chakra Pot' : 4407 # Full MP - 1 ally
	,'Dis-Charm' : 4418
	,'Dis-Mute' : 4419
	,'Dis-Potion' : 4416
	,'Dis-Stone' : 4420
	,'Dis-Stun' : 4417
    ,'Great Chakra' : 4408 # Full MP - party
    ,'Soma' : 4409 # Full HP/MP - 1 ally
    ,'Bead of Life' : 4411 # Full HP/MP - party

# INCENSES
    ,'Agility Incense' : 4442
    ,'Luck Incense' : 4443
    ,'Magic Incsene' : 4440
    ,'Strenght Incense' : 4438
    ,'Vitality Incesne' : 4441

# MOD
#    ,'Cursed Gospel' : 4460
}

# IMPORT
##################################################

# Save File (decrypted)
with open(rf'{pth}\SMT3HDDATA.sav_decrypted', 'rb') as f:
    sav_SMT3 = binascii.hexlify(f.read())

# DemonID File
df_IdDemon = pd.read_csv(f'{pth}/Demon.csv')

df_IdDemon = df_IdDemon.loc[
    ~(df_IdDemon['Skill_Name'].str.contains('Boss'))
    ,:
]

# SkillID File
df_IdSkill = pd.read_csv(
    f'{pth}/SkillList.txt'
    ,sep = ':'
    ,header = None
    ,names = ['ID_Decimal', 'Skill_Name']
)

df_IdSkill = df_IdSkill.loc[
    ~(df_IdSkill['Skill_Name'].str.contains('Attack'))
    & ~(df_IdSkill['Skill_Name'].str.contains('Reserve'))
    & ~(df_IdSkill['Skill_Name'].str.contains('\\?'))
    ,:
]

# FUNCTIONS
##################################################

def writeDemon (
    str_demon:str
    ,num_demonSlot:int
):
    num_demonStart = num_saveStart + 1096 + min(num_demonSlot - 1, 0) * 270 # first byte of demon in savefile (handles first as 0 or 1)

    # IMPORT
    ##################################################

    try: # check if file exists
        with open(f'{pth}/Compendium/{str_demon}.txt') as f:
            str_demonName = f.readline()[2:].strip()
            set_demonSkill = set([txt.split(':')[1].strip() for txt in f.readlines()[1:]])
    except:
        return 'ERROR: Invalid filename.'

    # PREPROCESSING
    ##################################################

    try: # check the demon's name spelling
        num_IdDemon = df_IdDemon.loc[df_IdDemon['Demon_Name'] == str_demonName, 'ID_Decimal'].item()
    except:
        return 'ERROR: Invalid Demon name.'

    dct_demon = { # create demon's dictionary with race info
        'DemonId' : {
            'Position' : num_demonStart
            ,'Value' : str_demonName
            ,'ID' : num_IdDemon
        }
    }

    # fetches skill given from df_IdSkill
    lst_demonSkillID = df_IdSkill.loc[
        (df_IdSkill['Skill_Name'].isin(set_demonSkill))
        ,'ID_Decimal'
    ].tolist()

    if 8 != len(lst_demonSkillID): # check the demon's skills spellings and number (expected 8)
            return 'ERROR: Invalid Demon skill(s) OR fewer than 8 given.'

    dct_demon.update({ # update demon's dictionary with skill info
        f'Skill_{p}' : {
            'Position' : num_demonStart + p
            ,'Value' : v
            ,'ID' : i
        }
        for p, v, i in zip([48, 52, 56, 60, 64, 68, 72, 76], set_demonSkill, lst_demonSkillID)
    })

    # WRITING
    ##################################################

    try:
        # ID & SKILLS
        for key in dct_demon.keys():
            hex_demonSkillID = binascii.hexlify(struct.pack('<L', dct_demon[key]['ID']))[:4]
            sav_SMT3 = sav_SMT3[:dct_demon[key]['Position'] * 2] + hex_demonSkillID + sav_SMT3[(dct_demon[key]['Position'] + 2) * 2:]

        # EXPERIENCE (same as Hero)
        num_heroExp = sav_SMT3[(num_saveStart + 28) * 2 : (num_saveStart + 28 + 4) * 2]
        sav_SMT3 = sav_SMT3[:(num_demonStart + 12) * 2] + num_heroExp + sav_SMT3[(num_demonStart + 12 + 4) * 2:]

        # LEVEL (same as Hero)
        num_heroLv = sav_SMT3[(num_saveStart + 32) * 2 : (num_saveStart + 32 + 1) * 2]
        num_heroLv = sav_SMT3[(num_saveStart + 32) * 2 : (num_saveStart + 32 + 1) * 2]
        sav_SMT3 = sav_SMT3[:(num_demonStart + 16) * 2] +  + sav_SMT3[(num_demonStart + 16 + 1) * 2:]

        # SKILL AMOUNT
        sav_SMT3 = sav_SMT3[:(num_demonStart + 44) * 2] + b'08' + sav_SMT3[(num_demonStart + 44 + 1) * 2:]
    except:
        return 'ERROR: Unable to write savefile.'

def writeHero (
    str_hero:str
):
    # IMPORT
    ##################################################

    try: # check if file exists
        with open(f'{pth}/Demifiend/{str_hero}.txt') as f:
            set_heroSkill = set([txt.split(':')[1].strip() for txt in f.readlines()[2:]])
    except:
        return 'ERROR: Invalid filename.'

    print(set_heroSkill)
    # PREPROCESSING
    ##################################################

    # fetches skill given from df_IdSkill
    lst_heroSkillID = df_IdSkill.loc[
        (df_IdSkill['Skill_Name'].isin(set_heroSkill))
        ,'ID_Decimal'
    ].tolist()

    if 8 != len(lst_heroSkillID): # check the hero's skills spellings and number (expected 8)
            return 'ERROR: Invalid Hero skill(s) OR fewer than 8 given.'

    dct_hero = { # create hero's dictionary with skill info
        f'Skill_{p}' : {
            'Position' : num_saveStart + p
            ,'Value' : v
            ,'ID' : i
        }
        for p, v, i in zip([64, 68, 72, 76, 80, 84, 88, 92], set_heroSkill, lst_heroSkillID)
    }
    print(dct_hero)

    # WRITING
    ##################################################

    try:
        for key in dct_hero.keys(): # SKILLS
            hex_heroSkillID = binascii.hexlify(struct.pack('<L', dct_hero[key]['ID']))[:4]
            sav_SMT3 = sav_SMT3[:dct_hero[key]['Position'] * 2] + hex_heroSkillID + sav_SMT3[(dct_hero[key]['Position'] + 2) * 2:]
    except:
        return 'ERROR: Unable to write savefile.'

# PREPROCESSING
##################################################

# Demon(s) (replace only existing demons in party)
writeDemon (
    str_demon = 'Proforma_SMT3'
    ,num_demonSlot = 1
)

# num_demonSlot = 2 [..] num_demonSlot = 12

# Hero
writeHero (
    str_hero = 'Proforma_SMT3'
)

# Money & Items
hex_macca = binascii.hexlify(struct.pack('<L', 5554333)) # number chosen to avoid overflow (reset to 0 Macca)
sav_SMT3 = sav_SMT3[:num_saveStart * 2] + hex_macca + sav_SMT3[(num_saveStart + 4) * 2:]

hex_items = hex(81)[2:].encode('utf-8') # number chosen to pickup new items
for itm in dct_items.values():
    sav_SMT3 = sav_SMT3[:(num_saveStart + itm) * 2] + hex_items + sav_SMT3[(num_saveStart + itm + 1) * 2:]

# EXPORT
##################################################
#with open(rf'{pth}\SMT3HDDATA.sav_decrypted', 'wb') as f:
#    f.write(binascii.unhexlify(sav_SMT3))