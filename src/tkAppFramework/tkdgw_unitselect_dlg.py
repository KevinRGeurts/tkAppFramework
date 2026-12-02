"""
This module defines the tkUnitSelectDlg class. It is a tkinter TopLevel window that enables the user to select a
particular unit from a unit group in a Units of Measurement System. The window grabs input and blocks until destoyed,
so it acts as a modal dialog.

Exported Classes:
    tkUnitSelectDlg -- A tkinter TopLevel window (dialog) that enables the user to select a
                       particular unit from a unit group in a Units of Measurement System.

Exported Exceptions:
    None    
 
Exported Functions:
    None
"""


# Standard imports
import tkinter as tk
from tkinter import ttk
import sysconfig
import logging

# Local imports
from tkAppFramework.uomsysadapter import UoMSysAdapter
from tkAppFramework.tkModalDialog import tkModalDialog


class tkUnitSelectDlg(tkModalDialog):
    """
    This class represents a tkModalDialog that enables the user to select a particular unit from a unit group in a
    Units of Measurement System.
    """
    def __init__(self, parent, dlg_input={}, apply_callback=None):
        """
        :parameter parent: The parent tkinter window for the dialog
        :param dlg_input: A dictionary of input parameters for the dialog, default is empty dictionary
            'uom_adapter': The Units of Measure System Adapter to be used by dialog, as UoMSysAdapter object
            'quantity_name': The name of the physical quantity for which a unit is being selected, as string
                Note: Intended to provide context for the user to understand what they are changing, e.g., 'pipe length'
            'unit_group_id': The ID of the unit group from which a unit is to be selected, as Any
            'initial_unit_id': The ID of the unit that should be initially selected, as Any or None
            'initial_unit_name': The name of the unit that should be initially selected, as string (could be '')
        """
        assert(isinstance(dlg_input, dict))
        if dlg_input['uom_adapter'] is not None:
            assert(isinstance(dlg_input['uom_adapter'], UoMSysAdapter))
        self._uom = dlg_input['uom_adapter']
        assert(isinstance(dlg_input['quantity_name'], str))
        self._quantity_name = dlg_input['quantity_name']
        self._group_id = dlg_input['unit_group_id']
        self._init_unit_id = dlg_input['initial_unit_id']
        self._selected_unit_id = self._init_unit_id
        assert(isinstance(dlg_input['initial_unit_name'], str))
        self._init_unit_name = dlg_input['initial_unit_name']
        self._selected_unit_name = self._init_unit_name

        # Call super classes' __init__
        dialog_title = 'Select units for ' + self._quantity_name
        help_file_path = sysconfig.get_path('data') + '\\Help\\tkAppFramework\\UnitSelectDialog_HelpFile.md'
        super().__init__(parent, title = dialog_title, help_file = help_file_path,
                         dlg_input=dlg_input, apply_callback=apply_callback, log_level = logging.INFO)

    def body(self, master):
        """
        Create dialog body.
        :parameter master: The parent tkinter window for the dialog
        :return: widget that should have initial focus
        This is an override of the base class method, and is called by the Dialog.__init__ method.
        """
        # Create a frame into which to pack the Listbox and it's scrollbar
        frame = tk.Frame(self)
        frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=5)
        
        # Create a Listbox for selecting from a list of units
        self._units_item_data = []
        self._lb_units = tk.Listbox(frame)
        self._lb_units.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Create a vertical Scrollbar and associate it with _lb_units
        self._scrollbar_vert = ttk.Scrollbar(frame, command=self._lb_units.yview)
        self._scrollbar_vert.pack(side=tk.RIGHT, fill=tk.Y)
        self._lb_units['yscrollcommand'] = self._scrollbar_vert.set

        # Fill the ListBox child widget with unit names from the unit group
        self._populate_unit_list()

        return self._lb_units # initial focus

    def _get_dialog_output_dict(self):
        """
        This method is an override of the base class method and is called by apply() to get the dialog output dictionary, which is then passed to the apply callback.
        :return: dlg_output, a dictionary of output results for the dialog, default is empty dictionary.
        """
        # dlg_output: A dictionary of output results for the dialog, default is empty dictionary.
        #   'selected_unit_id': The ID of the unit selected by the user, as Any
        #   'selected_unit_name': The name of the unit selected by the user, as string
        dlg_output = {}
        current_selection = self._lb_units.curselection()[0]
        self._selected_unit_id = self._units_item_data[current_selection]
        self._selected_unit_name = self._lb_units.get(current_selection)
        dlg_output['selected_unit_id'] = self._selected_unit_id
        dlg_output['selected_unit_name'] = self._selected_unit_name
        return dlg_output

    def apply(self):
        """
        Process the input obtained from the dialog.
        This method is an override of the base class method and is called automatically to process the user's input by
        tkinter.simpledialog.Dialog.ok(...).
        """
        dlg_output = self._get_dialog_output_dict()
        if self._apply_callback is not None:
            self._apply_callback(dlg_output['selected_unit_id'], dlg_output['selected_unit_name'])

    def _populate_unit_list(self):
        """
        Fill the ListBox child widget with unit names from the unit group.
        :return: None
        """
        # Get the list of unit IDs for the unit group
        unit_ids = self._uom.get_unit_ids_of_unit_group(self._group_id)
        # Iterate the list of unit IDs and populate both the list of selections and the list of item data
        initial_unit_selection = -1
        i = 0
        for uid in unit_ids:
            unit_names = self._uom.get_unit_names_for_unit(uid)
            for un in unit_names:
                self._units_item_data.append(uid)
                self._lb_units.insert(tk.END, un)
                if un == self._init_unit_name:
                    initial_unit_selection = i
                i += 1
        self._lb_units.selection_set(initial_unit_selection)
        self._lb_units.see(initial_unit_selection) # Scroll the listbox to make the initial selection visible
        self.update_idletasks()
        return None
