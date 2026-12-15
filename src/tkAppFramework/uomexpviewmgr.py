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
from typing import Self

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

        # TODO: Turn the unit group selection Labelframe, Listbox, and Scrallbar into a separate widget class that is-a Subject.

        # Create a LabelFrame for the unit group selection Listbox
        self._lf_ugrps = ttk.Labelframe(self, text='Select Unit Group')
        self._lf_ugrps.grid(column=0, row=0, sticky='NWES') # Grid-2
        self.columnconfigure(0, weight=1) # Grid-2
        self.rowconfigure(0, weight=1) # Grid-2
            
        # Create a Listbox for selecting from a list of unit group IDs
        self._ugrp_item_data = []
        self._lb_ugrps = tk.Listbox(self._lf_ugrps)
        self._lb_ugrps.grid(column=0, row=0, sticky='NWES') # Grid-2
        self._lf_ugrps.columnconfigure(0, weight=1) # Grid-2
        self._lf_ugrps.rowconfigure(0, weight=1) # Grid-2
        self._lb_ugrps.bind('<<ListboxSelect>>', lambda e: self._on_unit_group_selection(self._lb_ugrps.curselection()))

        # Create a vertical Scrollbar and associate it with _lb_ugrps
        self._scrollbar_vert = ttk.Scrollbar(self, command=self._lb_ugrps.yview)
        self._scrollbar_vert.grid(column=1, row=0, sticky='NWES') # Grid-2
        self._lb_ugrps['yscrollcommand'] = self._scrollbar_vert.set

        # Fill the ListBox child widget with unit names from the unit group
        self._populate_ugrp_list()

        _uom_adapter = self.getModel().UoMSystem
        self._dg = UoMExplorerWidget(self, uom_adapter=_uom_adapter)
        self.register_subject(self._dg, self.handle_data_grid_widget_update)
        self._dg.attach(self)
        self._dg.grid(column=2, row=0, sticky='NWES') # Grid-2
        self.columnconfigure(2, weight=1) # Grid-2
        self.rowconfigure(0, weight=1) # Grid-2

        # Force selection of first unit group ID in the listbox.
        self._lb_ugrps.selection_set(0)
        # Populate the datagrid with information about the available unit ids for the first unit group in the Units of Measurement (UoM) System.
        self._on_unit_group_selection(self._lb_ugrps.curselection())

        return None

    def _on_unit_group_selection(self, selection):
        """
        Handle the selection of a unit group ID from the Listbox.
        :parameter selection: The indices of the selected unit group ID in the Listbox, as tuple of ints
        :return None:
        """
        model = self.getModel()
        excluded_units = model.ExcludedUnits
        selected_unit_group_id = self._ugrp_item_data[selection[0]]
        self._dg.populate_data_grid(selected_unit_group_id, excluded_list=excluded_units)
        return None

    def _populate_ugrp_list(self):
        """
        Fill the ListBox child widget with unit group IDs from the UoMSystem.
        :return: None
        """
        uom_adapter = self.getModel().UoMSystem
        unit_group_ids = uom_adapter.get_available_unit_group_ids(sort=True)
        for ugrp_id in unit_group_ids:
            self._lb_ugrps.insert(tk.END, ugrp_id)
            self._ugrp_item_data.append(ugrp_id)
        return None

    def handle_model_update(self):
        """
        Handle updates from the model.
        :return None:
        """
        # Show a wait cursor, since this is a long-ish operation.
        self.winfo_toplevel().config(cursor='watch')
        self.winfo_toplevel().update()

        # We will assume that what happened is that the model has an updated unit exclusion list, and we need to update the UoMExplorerWidget to reflect that.
        self._on_unit_group_selection(self._lb_ugrps.curselection())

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
                        modified_unitid = self._dg.get_grid_element_value('Unit ID', record_index)
                        self.getModel().update_excluded_units(modified_unitid, modified_value)

        # Put the cursor back to normal.
        self.winfo_toplevel().config(cursor='')

        return None
