import chemical_config

test_data_1 = chemical_config.Chemical(unit_coefficient=0, storage_conc_mass=10, name='Goat IgG', molecular_weight=150000, reaction_ratio=1, final_conc_mass = 5.0)
test_data_2 = chemical_config.Chemical(unit_coefficient=0, storage_conc_molar=6, name='TCEP', reaction_ratio=10)
test_reaction = chemical_config.Reaction(reaction_volume=0.02, ration_type=True, substrate_main=test_data_1, substrate_secondary=test_data_2)

if __name__ == '__main__':
    print(test_data_2.storage_conc_volume)
