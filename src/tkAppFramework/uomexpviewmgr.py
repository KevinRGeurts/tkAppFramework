"""
This module defines the PandasDataFrameViewManager class, which is a concrete implementation of tkViewManager for a Pandas DataFrame viewer application.
Acts as Observer, and handles the interactions between the app's widgets.

Exported Classes:
    PandasDataFrameViewManager -- Concrete implementation of tkViewManager for a Pandas DataFrame viewer application.

Exported Exceptions:
    None    
 
Exported Functions:
    None
"""


# Standard imports
import tkinter as tk
from tkinter import ttk
from functools import partial
from tkinter.messagebox import askokcancel

# 3rd party package imports (e.g., from PyPi)


# Local imports
from tkAppFramework.tkViewManager import tkViewManager
from tkAppFramework.ObserverPatternBase import Subject
from tkAppFramework.uomexpwidget import UoMExplorerWidget
from tkAppFramework.tkdatagridwidget import tkDataGridWidget, UpdateHint, DataGridChangedRecordUpdateHint 


class UoMExplorerViewManager(tkViewManager):
    """
    Concrete implementation of tkViewManager. Acts as Observer, and handles the interactions between Pandas DataFrame viewer app's widgets.
    """
    def __init__(self, parent) -> None:
        """
        :parameter parent: The parent widget of this widget, The UoMExplorerApp, which hereafter will be
        accessed as self.master.
        """
        self._dg = None  # DataGrid widget
        tkViewManager.__init__(self, parent)
        
    def _CreateWidgets(self):
        """
        Implementation of tkViewManager._CreateWidgets().
        Sets up and registers the child widgets of the UoMExplorerViewManager widget.
        :return None:
        """
        if self._dg is not None:
            self._dg._deleteAllRecords()
            self._dg.destroy()
            self._dg = None
        
        _uom_adapter = self.getModel().UoMSystem
        self._dg = UoMExplorerWidget(self, uom_adapter=_uom_adapter)
        self.register_subject(self._dg, self.handle_data_grid_widget_update)
        self._dg.attach(self)
        self._dg.grid(column=0, row=0, sticky='NWES') # Grid-2
        self.columnconfigure(0, weight=1) # Grid-2
        self.rowconfigure(0, weight=1) # Grid-2

        return None

    def handle_model_update(self):
        """
        Handle updates from the model.
        :return None:
        """
        # Show a wait cursor, since this is a long-ish operation.
        self.winfo_toplevel().config(cursor='watch')
        self.winfo_toplevel().update()

        model = self.getModel()

        # We will assume that what happened is that the model has an updated unit exclusion list, and we need to update the UoMExplorerWidget to reflect that.
        # First, clear the 'Excluded?' column in the UoMExplorerWidget.
        for reci in range(self._dg.num_records):
            self._dg.set_grid_element_value('Excluded?', reci, False)
        # Second, get the list of excluded units from the model, and set the 'Excluded?' column in the UoMExplorerWidget for those units.
        excluded_list = model.ExcludedUnits
        for eu in excluded_list:
            reci = self._dg.get_units_record_index(self._dg.build_unit_id(eu[0], eu[1]))
            if reci is not None:
                # Update the record to reflect the exclusion
                self._dg.set_grid_element_value('Excluded?', reci, True)

        # Put the cursor back to normal.
        self.winfo_toplevel().config(cursor='')

        return None
        
    def handle_data_grid_widget_update(self, hints=None):
        """
        Handle updates from data grid widget.
        :parameter hints: List of optional hints providing context for datagrid updates, as [UpdateHint]
        :return None:
        """
        # Show a wait cursor, since this is a long-ish operation.
        self.winfo_toplevel().config(cursor='watch')
        self.master.master.update()

        # Handle any update hints
        if hints is not None:
            assert(isinstance(hints, list))
            for hint in hints:
                assert(isinstance(hint, UpdateHint))
                if isinstance(hint, DataGridChangedRecordUpdateHint):
                    # Determine the field name and record index of the modified element.
                    field_name = hint.changed_record_field
                    record_index = hint.changed_record_index
                    if record_index > -1 and field_name == 'Excluded?':
                        # The update is for a record element and not for a field header element, and for the 'Excluded?' field, and is thus a value change.
                        modified_value = self._dg.get_grid_element_value(field_name, record_index)
                        modified_groupid = self._dg.get_grid_element_value('Unit Group ID', record_index)
                        modified_unitid = self._dg.get_grid_element_value('Unit ID', record_index)
                        self.getModel().update_excluded_units(modified_groupid, modified_unitid, modified_value)

        # Put the cursor back to normal.
        self.winfo_toplevel().config(cursor='')

        return None
