"""
This module defines the UoMExplorerViewManager class, which is a concrete implementation of tkViewManager for a Units of Measurement (UoM) Explorer application.
Acts as Observer, and handles the interactions between the app's widgets.

Exported Classes:
    UoMExplorerViewManager -- Concrete implementation of tkViewManager for a Units of Measurement (UoM) Explorer application.
    UnitGroupSelectionWidget -- A tkinter label frame widget that enables selection of a unit group ID from a list of available unit group IDs.

Exported Exceptions:
    None    
 
Exported Functions:
    None
"""


# Standard imports
import tkinter as tk
from tkinter import ttk


# 3rd party package imports (e.g., from PyPi)


# Local imports
from tkAppFramework.tkViewManager import tkViewManager
from tkAppFramework.ObserverPatternBase import Subject
from tkAppFramework.uomexpwidget import UoMExplorerWidget
from tkAppFramework.tkdatagridwidget import UpdateHint, DataGridChangedRecordUpdateHint 


class UoMExplorerViewManager(tkViewManager):
    """
    Concrete implementation of tkViewManager. Acts as Observer, and handles the interactions between Units of Measurement (UoM) Explorer app's widgets.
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
        # Create and register the unit group selection widget
        self._ugrpwid = UnitGroupSelectionWidget(self)
        self.register_subject(self._ugrpwid, self.handle_unit_group_selection_widget_update)
        self._ugrpwid.attach(self)
        self._ugrpwid.grid(column=0, row=0, sticky='NWES') # Grid-2
        self.columnconfigure(0, weight=1) # Grid-2
        self.rowconfigure(0, weight=1) # Grid-2

        # Create and register the Units of Measurement (UoM) Explorer Widget
        _uom_adapter = self.getModel().UoMSystem
        self._dg = UoMExplorerWidget(self, uom_adapter=_uom_adapter)
        self.register_subject(self._dg, self.handle_data_grid_widget_update)
        self._dg.attach(self)
        self._dg.grid(column=2, row=0, sticky='NWES') # Grid-2
        self.columnconfigure(2, weight=1) # Grid-2
        self.rowconfigure(0, weight=1) # Grid-2

        # Populate the unit group selection widget with available unit group IDs from the Units of Measurement (UoM) System.
        model = self.getModel()
        ugrp_lst = model.UoMSystem.get_available_unit_group_ids()
        self._ugrpwid.populate_ugrp_list(unit_group_ids=ugrp_lst)
        self._ugrpwid.set_state(ugrp_lst[0])  # Set the initial selection to the first unit group ID in the list.

        # Populate the datagrid with information about the available unit ids for the selected unit group in the Units of Measurement (UoM) System.
        self.handle_unit_group_selection_widget_update()    

        return None

    def handle_model_update(self):
        """
        Handle updates from the model.
        :return None:
        """
        # We will assume that what happened is that the model has an updated unit exclusion list, and we need to update the UoMExplorerWidget to reflect that.
        self.handle_unit_group_selection_widget_update()
        return None
    
    def handle_unit_group_selection_widget_update(self, hints=None):
        """
        Handle updates from unit group selection widget.
        :parameter hints: List of optional hints providing context for unit group selection updates, as [UpdateHint]
        :return None:
        """
        # Show a wait cursor, since this is a long-ish operation.
        self.winfo_toplevel().config(cursor='watch')
        self.winfo_toplevel().update()

        # Populate the datagrid with information about the available unit ids for the selected unit group in the Units of Measurement (UoM) System.
        model = self.getModel()
        excluded_units = model.ExcludedUnits
        selected_unit_group_id = self._ugrpwid.get_state()
        self._dg.populate_data_grid(selected_unit_group_id, excluded_list=excluded_units)
        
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


class UnitGroupSelectionWidget(ttk.Labelframe, Subject):
    """
    Class represents a tkinter label frame, the widget contents of which enables selection of a unit group ID from a list of available unit group IDs.
    Class is also a Subject in Observer design pattern.
    """
    def __init__(self, parent) -> None:
        """
        :parameter parent: tkinter widget that is the parent of this widget, in this case the tkMandelbrotsetViewManager
        """
        ttk.Labelframe.__init__(self, parent, text="Select Unit Group")
        Subject.__init__(self)
        self._CreateWidgets()

    def _CreateWidgets(self):
        """
        This method is called by __init__() to create the child widgets of the UnitGroupSelectionWidget.
        :return None:
        """
        # Create a Listbox for selecting from a list of unit group IDs
        self._ugrp_item_data = []
        self._lb_ugrps = tk.Listbox(self)
        self._lb_ugrps.grid(column=0, row=0, sticky='NWES') # Grid-2
        self.columnconfigure(0, weight=1) # Grid-2
        self.rowconfigure(0, weight=1) # Grid-2
        self._lb_ugrps.bind('<<ListboxSelect>>', self._on_unit_group_selection)

        # Create a vertical Scrollbar and associate it with _lb_ugrps
        self._scrollbar_vert = ttk.Scrollbar(self, command=self._lb_ugrps.yview)
        self._scrollbar_vert.grid(column=1, row=0, sticky='NWES') # Grid-2
        self._lb_ugrps['yscrollcommand'] = self._scrollbar_vert.set

        return None

    def _on_unit_group_selection(self, event):
        """
        Handle the selection of a unit group ID from the Listbox.
        :parameter event: The tkinter event object associated with the Listbox selection event.
        :return None:
        """
        self.notify()  # Notify observers that a unit group selection has occurred.
        return None

    def populate_ugrp_list(self, unit_group_ids=[]):
        """
        Fill the ListBox child widget with unit group IDs from the UoMSystem.
        :parameter unit_group_ids: List of unit group IDs to populate the ListBox with, as [Any]
            Note: The unit group IDs must support str() conversion.
        :return: None
        """
        for ugrp_id in unit_group_ids:
            self._lb_ugrps.insert(tk.END, str(ugrp_id))
            self._ugrp_item_data.append(ugrp_id)
        return None

    def set_state(self, unit_group_id):
        """
        Set the selection of the unit group ID in the listbox.
        :parameter unit_group_id: The unit group ID to select, as Any
        :return: None
        """
        for item in self._ugrp_item_data:
            if item == unit_group_id:
                index = self._ugrp_item_data.index(item)
                self._lb_ugrps.selection_clear(0, tk.END)
                self._lb_ugrps.selection_set(index)
                self.notify()  # Notify observers that a unit group selection has occurred.
                break
        return None

    def get_state(self):
        """
        Returns the unit_group_id of the currently selected unit group.
        :return: Selected unit group ID, as Any, or None (if no unit group is selected)
        """
        selection = self._lb_ugrps.curselection()
        if selection:
            return self._ugrp_item_data[selection[0]]
        return None

    def disable(self, disabled=True):
        """
        Used to set if widget's listbox for unit group selection is disabled or enabled.
        :parameter disabled: True if the widget's unit group selection listbox should be disabled, False if it should be enabled, boolean
        :return None:
        """
        # Handle unit group selection listbox
        if disabled:
            self._lb_ugrps.config(state='disabled')
        else:
            self._lb_ugrps.config(state='normal')
        return None
