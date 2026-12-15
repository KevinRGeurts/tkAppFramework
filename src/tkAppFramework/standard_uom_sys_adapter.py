"""
Defines a concrete implementation of UoMSysAdapter for PyPi units-of-measurement package.

Exported Classes:
    StandardUoMSysAdapter -- A concrete implementation of UoMSysAdapter for PyPi units-of-measurement package.

Exported Exceptions:
    None    
 
Exported Functions:
    None
"""

# Standard
import sysconfig

# Third Party
from units_of_measurement import load

# Local
from tkAppFramework.uomsysadapter import UoMSysAdapter 


class StandardUoMSysAdapter(UoMSysAdapter):
    """
    A concrete implementation of UoMSysAdapter for PyPi units-of-measurement package.
    https://pypi.org/project/units-of-measurement/
    Given the comprehensive nature of the PyPi units-of-measurement package, this adapter is expected to be useful
    for most applications that require Units of Measurement System (UoMSys) functionality.
    """
    def __init__(self, included_systems=[], exclusion_list_file = None):
        """
        :parameter included_systems: A list of the unit systems to include in the UoMSysAdapter, as [string].
            Notes: (1) If included_systems is empty, then all unit systems in the PyPi units-of-measurement package will be included.
                       Otherwise, a list of unit system IDs (e.g., ['SI', 'Metric']) must be provided in the included_systems list,
                       and only those unit systems will be included in the UoMSysAdapter. As [Any]
                   (2) The PyPi units-of-measurement package includes the following unit systems: ['SI', 'Metric', 'Imperial', 'CGS', 'Nautical', 'Astronomical', 'Atomic/Natural', 'IEC', 'Information', 'Ancient Roman', 'other']
        :parameter exclusion_list_file:  CSV file containing the list of units to exclude, as file-like object
        """
        uom_sys = load()
        super().__init__(unit_sys=uom_sys)

        # Filter out any units that are not in the included_systems list, if included_systems is not empty.
        assert(isinstance(included_systems, list))
        if len(included_systems) > 0:
            for usys in included_systems:
                if usys not in ['SI', 'Metric', 'Imperial', 'CGS', 'Nautical', 'Astronomical', 'Atomic/Natural', 'IEC', 'Information', 'Ancient Roman', 'other']:
                    raise ValueError(f"Invalid unit system '{usys}' specified in included_systems list.")
            self._unit_sys = [u for u in self._unit_sys if u['system'] in included_systems]

        if exclusion_list_file:
            with exclusion_list_file as f:
                exc_list = [line.strip() for line in f.readlines()]
                for exc_unit in exc_list:
                    (units_property, units_unit) = self.parse_unit_id(exc_unit)
                    to_remove = [u for u in self._unit_sys if (u['property']==units_property) and (u['unit']==units_unit)]
                    for u in to_remove:
                        self._unit_sys.remove(u)        
        
    def get_available_unit_group_ids(self, sort=True):
        """
        Return the list of unit group IDs available in the adapted Units of Measurement (UoM) System.
        :param sort: Whether to sort the list of unit group IDs, as boolean
            Note: (1) If True, and unit group  IDs are strings, the returned list should be alphabetized by the child implementation.
                  (2) If True, and unit group IDs are not strings, the returned list may be sorted by the child implementation in a way that is appropriate for the type of unit IDs
        :return: A list of the unit group IDs available in the adapted Units of Measurement (UoM) System, as [string]          
        """
        withdups = [u['property'] for u in self._unit_sys]
        nodups = []
        for ugid in withdups:
            if ugid not in nodups:
                nodups.append(ugid)
        if sort:
            nodups.sort()
        return nodups

    def get_unit_ids_of_unit_group(self, unit_group_id, sort=True):
        """
        Get the unit IDs of the units in the unit group specified by unit_group_id.
        :param unit_group_id: The ID of the unit group (i.e. the unit['property']) to get the unit IDs of, as string
        :param sort: Whether to sort (alphabetize) the list of unit IDs, as boolean
        :return: A list of unit IDs of the units in the specified unit group, as [string],
                 where each unit ID is of the form '<<units_property><units_unit>>'
        """
        super().get_unit_ids_of_unit_group(unit_group_id, sort)
        # Get all the units for the specified unit group
        units_list = [u for u in self._unit_sys if u['property'] == unit_group_id]
        uid_list = [self.build_unit_id(u['property'], u['unit']) for u in units_list]
        if sort:
            uid_list.sort()
        return uid_list

    def get_unit_names_for_unit(self, unit_id, sort=True):
        """
        Get the unit names (synonyms) of the unit specified by unit_id.
        :parameter unit_id: The ID of the unit to get the synonyms for, as string of format '<<units_property><units_unit>>'
        :parameter sort: Whether to sort (alphabetize) the list of names, as boolean
        :return: A list of synonyms of the unit with the specified unit ID, as [strings]
        """
        super().get_unit_names_for_unit(unit_id, sort)
        name_list = []
        unit = next(u for u in self._unit_sys if self.build_unit_id(u['property'], u['unit']) == unit_id)
        # Add the unit_id itself to the list of names
        name_list.append(unit['unit'])
        # Add the symbol of the unit to the list of names
        usymbol = unit['symbol']
        name_list.append(usymbol)
        # Add the plural of the unit to the list of names
        uplural = unit['plural']
        name_list.append(uplural)
        # Add any synonyms (e.g. metre for meter) of the unit to the list of names
        usynonyms = []
        try:
            usynonyms = unit['synonyms']
        except KeyError:
            pass
        name_list.extend(usynonyms)
        if sort:
            name_list.sort()
        return name_list

    def convert(self, from_unit_id, to_unit_id, value):
        """
        Convert value from the unit specified by from_unit_id to the unit specified by to_unit_id.
        :parameter from_unit_id: The ID of the unit to convert from, as string of format '<<units_property><units_unit>>'
        :parameter to_unit_id: The ID of the unit to convert to, as string of format '<<units_property><units_unit>>'
        :parameter value: The value to convert, as float.
        :return: The converted value, as float. 
        """
        from_unit = next(u for u in self._unit_sys if self.build_unit_id(u['property'], u['unit']) == from_unit_id)
        to_unit = next(u for u in self._unit_sys if self.build_unit_id(u['property'], u['unit']) == to_unit_id)
        ret_val = None
        if from_unit['property'] != 'thermodynamic temperature':
            # convert from_unit_id to base units
            base_value = value * from_unit['conversion_factor']
            # convert base units to to_unit_id
            ret_val = base_value / to_unit['conversion_factor']
        else:
            # convert from_unit_id to temperature base units
            fu_cf = from_unit['conversion_factor']
            try:
                fu_co = from_unit['conversion_offset']
            except KeyError:
                fu_co = 0
            base_value = (value + fu_co) * fu_cf
            # convert temperature base units to to_unit_id
            tu_cf = to_unit['conversion_factor']
            try:
                tu_co = to_unit['conversion_offset']
            except KeyError:
                tu_co = 0
            ret_val = (base_value / tu_cf) - tu_co
        return ret_val

    def get_base_unit_id_for_unit_group(self, unit_group_id):
        """
        Get the unit ID of the "base" unit in the unit group specified by unit_group_id.
        Note: The "base" unit is uniquely defined by paticular Units of Measurement System (UoMSys)
              for each unit group. Collectively for all unit groups, base units are the set of units
              used "internally" by the application/model so that calculations are done consistently and
              correctly. 
        :param unit_group_id: The ID of the unit group (i.e. the unit['property']) to get the base unit ID of, as string
        :return: The base unit ID of the specified unit group, as string
        """
        a_unit_id = self.get_unit_ids_of_unit_group(unit_group_id)[0]
        (units_property, units_unit) = self.parse_unit_id(a_unit_id)
        a_unit = next(u for u in self._unit_sys if self.build_unit_id(u['property'], u['unit']) == a_unit_id)
        base_unit_id = self.build_unit_id(units_property, a_unit['reference_unit'])
        return base_unit_id

    def build_unit_id(self, units_property, units_unit):
        """
        Build a unique unit ID from the specified unit['property'] and unit['unit'].
        :param units_property: The property of the unit, as string
        :param units_unit: The unit itself, as string
        :return: The unique unit ID, as string of form '<<units_property><units_unit>>'
        """
        unit_id = f"<<{units_property}><{units_unit}>>"
        return unit_id

    def parse_unit_id(self, unit_id):
        """
        Parse the specified unit ID into its constituent unit['property'] and unit['unit'].
        :param unit_id: The unique unit ID to parse, as string of form '<<units_property><units_unit>>'
        :return: A tuple of (units_property, units_unit), as (string, string)
        """
        # TODO: Pobably better to implement this with regex to enable error testing of input unit_id.
        units_property = unit_id.split('><')[0][2:]
        units_unit = unit_id.split('><')[1][:-2]
        return (units_property, units_unit)
