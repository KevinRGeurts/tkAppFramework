"""
This module defines the UoMExplorerWidget class, which is a child of tkDataGridWidget.

Exported Classes:
    UoMExplorerWidget -- Child of tkDataGridWidget for viewing the contents of a Units of Measurement (UoM) System in a grid format.

Exported Exceptions:
    None    
 
Exported Functions:
    None

Logging:
    The UoMExplorerWidget logs to the logger of it's parent.
"""

# standard imports
import logging

# 3rd party imports (e.g., from PyPi))


# library imports
from tkAppFramework.tkdatagridwidget import tkDataGridWidget, FieldType, FieldConfiguration, DataGridUserAbilities 
from tkAppFramework.uomsysadapter import UoMSysAdapter


class UoMExplorerWidget(tkDataGridWidget):
    """
    Child of tkDataGridWidget for viewing the contents of a Units of Measurement (UoM) System in a grid format.
    """
    def __init__(self, parent, uom_adapter=None, log_level = logging.INFO):
        """
        :parameter parent: tkinter widget that is the parent of this widget
        :parameter uom_adapter: Units of Measurement System to be displayed in the widget, as UoMSysAdapter object
        :parameter log_level: The logging level to set for the logger, e.g., logging.DEBUG, logging.INFO, etc.
        """
        assert(isinstance(uom_adapter, UoMSysAdapter))
        self._uom2exp = uom_adapter
        # Build fields for the tkDataGridWidget
        field_configurations = [FieldConfiguration('Excluded?', FieldType.BOOL, 'editable', None, None, None, ''),
                                FieldConfiguration('Unit ID', FieldType.TEXT, 'read_only', None, None, None, ''),
                                FieldConfiguration('Unit Names', FieldType.TEXT, 'read_only', None, None, None, '')]        
        _user_abilities = DataGridUserAbilities(can_insert_field=False, can_delete_field=False, can_insert_record=False,
                                               can_delete_record=False)
        super().__init__(parent, title='UoM Data Grid', fields_config=field_configurations, num_records=0,
                                    log_level = log_level, user_abilities=_user_abilities)

    def populate_data_grid(self, unit_group_id, excluded_list=[]):
        """
        Populate the datagrid with information about the available unit ids for the specified unit group in the Units of Measurement (UoM) System.
        :parameter unit_group_id: The unit group ID to populate the datagrid with, as Any
            Note: (1) The unit_group_id must support str().
        :parameter excluded_list: A list of unit IDs that are excluded, as [Any]
        :return None:
        """
        # Show a wait cursor, since this is a long-ish operation.
        self.winfo_toplevel().config(cursor='watch')
        self.winfo_toplevel().update()

        self._deleteAllRecords()

        reci = -1
        for unitid in self._uom2exp.get_unit_ids_of_unit_group(unit_group_id):
            self._insertRecordAfter(reci)
            reci+= 1
            self.set_grid_element_value('Unit ID', reci, str(unitid))
            self.set_grid_element_value('Unit Names', reci, ', '.join(self._uom2exp.get_unit_names_for_unit(unitid)))
            if unitid in excluded_list:
                self.set_grid_element_value('Excluded?', reci, True)

        # Put the cursor back to normal.
        self.winfo_toplevel().config(cursor='')
        return None

    def get_units_record_index(self, unitid):
        """
        Get the record index of the record corresponding to the specified unitid.
        :parameter unitid: The unit ID of the unit to get the record index for, as string of format '<<units_property><units_unit>>'
        :return: The record index of the record corresponding to the specified unitid, as integer, or None if not found.
        """
        for reci in range(self.get_num_records()):
            if self.get_grid_element_value('Unit ID', reci) == unitid:
                return reci
        return None
