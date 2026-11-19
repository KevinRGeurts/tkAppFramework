"""
This module provides unit tests for StandardUoMSysAdapter class.
"""


# Standard imports
import unittest

# Local imports
from tkAppFramework.standard_uom_sys_adapter import StandardUoMSysAdapter


class Test_StandardUoMSysAdapter(unittest.TestCase):
    def test_init(self):
        adapter = StandardUoMSysAdapter()
        self.assertIsNotNone(adapter._unit_sys)

    def test_init_bad_included_system(self):
        with self.assertRaises(ValueError):
            adapter = StandardUoMSysAdapter(included_systems=['SI', 'InvalidSystem'], exclusion_list=False)

    def test_get_unit_ids_of_unit_group(self):
        adapter = StandardUoMSysAdapter(included_systems=['SI', 'Imperial'], exclusion_list=True)
        # Note: Standard exclusion list is '<<length><attometer>>', '<<length><chain>>'
        unit_group_id = 'length'
        exp_val = ['<<length><centimeter>>', '<<length><data mile>>',
                   '<<length><decameter>>', '<<length><decimeter>>', '<<length><exameter>>', '<<length><fathom>>',
                   '<<length><femtometer>>', '<<length><foot>>', '<<length><foot (U.S. survey)>>', '<<length><gigameter>>',
                   '<<length><hectometer>>', '<<length><inch>>', '<<length><kilometer>>', '<<length><megameter>>', '<<length><meter>>',
                   '<<length><microinch>>', '<<length><micrometer>>', '<<length><mil>>', '<<length><mile>>',
                   '<<length><mile (U.S. survey)>>', '<<length><millimeter>>', '<<length><nanometer>>', '<<length><petameter>>',
                   '<<length><pica (computer)>>', "<<length><pica (printer's)>>", '<<length><picometer>>', '<<length><point (computer)>>',
                   "<<length><point (printer's)>>", '<<length><quectometer>>', '<<length><quettameter>>', '<<length><rod>>',
                   '<<length><ronnameter>>', '<<length><rontometer>>', '<<length><terameter>>', '<<length><yard>>', '<<length><yoctometer>>',
                   '<<length><yottameter>>', '<<length><zeptometer>>', '<<length><zettameter>>', '<<length><furlong>>']
        act_val = adapter.get_unit_ids_of_unit_group(unit_group_id, sort=False)
        self.assertListEqual(exp_val, act_val)

    def test_get_unit_names_for_unit(self):
        adapter = StandardUoMSysAdapter()
        unit_id='<<length><foot>>'
        exp_val = ['foot', 'ft', 'feet']
        act_val = adapter.get_unit_names_for_unit(unit_id, sort=False)
        self.assertListEqual(exp_val, act_val)

    def test_convert_not_temperature(self):
        adapter = StandardUoMSysAdapter()
        from_unit_id = '<<length><foot>>'
        to_unit_id = '<<length><inch>>'
        exp_val = 12.0
        act_val = adapter.convert(from_unit_id, to_unit_id, 1.0)
        self.assertAlmostEqual(exp_val, act_val)

    def test_convert_temperature_F2K(self):
        adapter = StandardUoMSysAdapter()
        from_unit_id = '<<thermodynamic temperature><degree Fahrenheit>>'
        to_unit_id = '<<thermodynamic temperature><kelvin>>'
        exp_val = 373.15
        act_val = adapter.convert(from_unit_id, to_unit_id, 212.0)
        self.assertAlmostEqual(exp_val, act_val)

    def test_convert_temperature_C2F(self):
        adapter = StandardUoMSysAdapter()
        from_unit_id = '<<thermodynamic temperature><degree Celsius>>'
        to_unit_id = '<<thermodynamic temperature><degree Fahrenheit>>'
        exp_val = 212.0
        act_val = adapter.convert(from_unit_id, to_unit_id, 100.0)
        self.assertAlmostEqual(exp_val, act_val)

    def test_get_base_unit_id_for_unit_group(self):
        adapter = StandardUoMSysAdapter()
        unit_group_id = 'length'
        exp_val = '<<length><meter>>'
        act_val = adapter.get_base_unit_id_for_unit_group(unit_group_id)
        self.assertEqual(exp_val, act_val)

    def test_build_unit_id(self):
        adapter = StandardUoMSysAdapter()
        units_property = 'length'
        units_unit = 'foot'
        exp_val = '<<length><foot>>'
        act_val = adapter.build_unit_id(units_property, units_unit)
        self.assertEqual(exp_val, act_val)

    def test_parse_unit_id(self):
        adapter = StandardUoMSysAdapter()
        unit_id = '<<length><foot>>'
        exp_val = ('length', 'foot')
        act_val = adapter.parse_unit_id(unit_id)
        self.assertTupleEqual(exp_val, act_val)


if __name__ == '__main__':
    unittest.main()
