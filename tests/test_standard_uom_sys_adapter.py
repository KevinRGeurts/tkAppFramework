"""
This module provides unit tests for StandardUoMSysAdapter class.
"""


# Standard imports
import unittest
import io

# Local imports
from tkAppFramework.standard_uom_sys_adapter import StandardUoMSysAdapter


class Test_StandardUoMSysAdapter(unittest.TestCase):
    def test_init(self):
        adapter = StandardUoMSysAdapter()
        self.assertIsNotNone(adapter._unit_sys)

    def test_init_bad_included_system(self):
        with self.assertRaises(ValueError):
            adapter = StandardUoMSysAdapter(included_systems=['SI', 'InvalidSystem'])

    def test_get_unit_ids_of_unit_group(self):
        csv_content = '<<length><attometer>>\n<<length><chain>>'
        f = io.StringIO(csv_content)
        adapter = StandardUoMSysAdapter(included_systems=['SI', 'Imperial'], exclusion_list_file=f)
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

    def test_get_available_unit_group_ids(self):
        adapter = StandardUoMSysAdapter()
        # Test sorted list of unit group ids
        exp_val = ['absement', 'absorbed dose', 'absorbed dose rate', 'acceleration', 'action', 'amount of substance', 'angle', 'angular absement', 'angular acceleration', 'angular jerk', 'angular momentum', 'angular velocity', 'area', 'areal density of states', 'areal heat capacity', 'areal mass density', 'areal number density', 'areal number rate', 'available energy', 'capacitance', 'catalytic activity', 'catalytic activity concentration', 'compressibility coefficient', 'curvature', 'diffusion coefficient', 'dose equivalent', 'dynamic viscosity', 'electric charge', 'electric charge areal density', 'electric charge linear density', 'electric charge volumetric density', 'electric current', 'electric current density', 'electric dipole moment', 'electric displacement field', 'electric field', 'electric flux', 'electric permittivity', 'electric potential', 'electric quadrupole moment', 'electrical conductance', 'electrical conductivity', 'electrical mobility', 'electrical resistance', 'electrical resistivity', 'energy', 'energy density', 'exposure', 'fluidity', 'force', 'frequency', 'frequency drift', 'fuel consumption', 'heat capacity', 'heat flux density', 'heat transfer', 'illuminance', 'inductance', 'information', 'information rate', 'inverse velocity', 'jerk', 'kinematic viscosity', 'length', 'linear density of states', 'linear mass density', 'linear number density', 'linear number rate', 'linear power density', 'logarithmic ratio', 'luminance', 'luminous efficacy', 'luminous emittance', 'luminous flux', 'luminous intensity', 'magnetic field strength (H field)', 'magnetic flux', 'magnetic flux density', 'magnetic moment', 'magnetic permeability', 'mass', 'mass concentration', 'mass density', 'mass flux', 'mass fraction', 'mass per energy', 'mass rate', 'molality', 'molar concentration', 'molar energy', 'molar flux', 'molar heat capacity', 'molar mass', 'molar radioactivity', 'molar volume', 'moment of inertia', 'momentum', 'permeability', 'power', 'power rate', 'pressure', 'radiant exposure', 'radiant intensity', 'radioactivity', 'ratio', 'reciprocal length', 'responsivity', 'solid angle', 'specific area', 'specific heat capacity', 'specific power', 'specific radioactivity', 'specific volume', 'spectral flux density', 'spectral power', 'spectral radiance', 'stellar brightness', 'surface electric current density', 'surface tension', 'temperature coefficient', 'temperature gradient', 'temperature interval', 'temperature rate', 'thermal conductance', 'thermal conductivity', 'thermal resistance', 'thermodynamic temperature', 'time', 'time squared', 'torque', 'velocity', 'volume', 'volume rate', 'volumetric density of states', 'volumetric heat capacity', 'volumetric number density', 'volumetric number rate', 'volumetric power density']
        act_val = adapter.get_available_unit_group_ids()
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
