"""
This module defines the UoMExplorerModel c, which is the Model object for the UoMExplorerApp, following the tkAppFramework.

Exported classes:
    UoMExplorerModel: Class that is the Model object for the UoMExplorerApp.

Exported functions:
    None

Exported exceptions:
    None
"""


# standard library imports
import sysconfig

# third-party imports


# local package imports
from tkAppFramework.model import Model
from tkAppFramework.uomsysadapter import UoMSysAdapter


class UoMExplorerModel(Model):
    """
    Class is the Model object for the UoMExplorerApp, following the tkAppFramework.
    """
    def __init__(self, uom_sys = UoMSysAdapter):
        """
        Initialize the UoMExplorerModel.
        """
        assert(isinstance(uom_sys, UoMSysAdapter))
        super().__init__()
        self._uom = uom_sys
        self._excluded_units = []

    @property
    def UoMSystem(self):
        return self._uom

    @property
    def ExcludedUnits(self):
        return list(self._excluded_units) # Return a copy of the list to prevent external modification.

    def update_excluded_units(self, unit_id, is_excluded):
        """
        Update the list of excluded units.
        :parameter unit_id: The ID of the unit.
        :parameter is_excluded: A boolean indicating whether the unit is excluded.
        :return: None
        """
        if is_excluded and not unit_id in self._excluded_units:
            self._excluded_units.append(unit_id)
        elif not is_excluded and unit_id in self._excluded_units:
            self._excluded_units.remove(unit_id)
        # TODO: Don't notify. This may not be correct, but at least needs to be explained.
        # self.notify()

    def readModelFromFile(self, file, filetype) -> None:
        """
        Method for reading unit exclusion list data from a file-like object
        :parameter file: A file-like object from which to read the unit exlusion list data.
        :parameter filetype: A string indicating the type of file (only 'csv' currently supported).
        :return: None
        """
        assert(isinstance(filetype, str))
        assert filetype in ['.csv'], f"Unsupported file type: {filetype}. Supported types are: 'csv'."
        
        # Empty the current list of excluded units
        self._excluded_units.clear()

        with file as f:
            exc_list = [line.strip() for line in f.readlines()]
            for exc_unit in exc_list:
                self._excluded_units.append(exc_unit)

        self.notify()
        return None

    def writeModelToFile(self, file, filetype) -> None:
        """
        Method for writing unit exclusion list data to a file-like object.
        :parameter file: A file-like object to which to write the unit exclusion list data.
        :parameter filetype: A string indicating the type of file (only 'csv' currently supported).
        :return: None
        """
        assert(isinstance(filetype, str))
        assert filetype in ['.csv'], f"Unsupported file type: {filetype}. Supported types are: 'csv'."

        with file as f:
            for unit_id in self._excluded_units:
                f.write(f"{unit_id}\n")
        return None

