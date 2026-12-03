"""
This module defines the tkBuildFigureDlg class.
It is a concrete implementation of the tkModalDialog class that enables the user to construct an instance of one of the children of DataGridFigureTemplate.

Exported Classes:
    tkBuildFigureDlg -- A concrete implementation of tkModalDialog that enables the user to construct an instance
                        of one of the children of DataGridFigureTemplate

Exported Exceptions:
    None    
 
Exported Functions:
    None
"""


# Standard imports
import logging
import sysconfig
import tkinter as tk
from tkinter import ttk
from tkinter.messagebox import showerror

# Third-party imports
from matplotlib.colors import BASE_COLORS

# Local imports
from tkAppFramework.tkModalDialog import tkModalDialog


class tkBuildFigureDlg(tkModalDialog):
    """
    This class represents a tkModalDialog that enables the user to construct an instance
    of one of the children of DataGridFigureTemplate.
    """
    def __init__(self, parent, dlg_input={}, apply_callback=None):
        """
        :parameter parent: The parent tkinter window for the dialog
        :param dlg_input: A dictionary of input parameters for the dialog, default is empty dictionary
            'fig_types': The types of figures that can be built, as list of strings (Must be from list ['scatter', 'bar', 'box', 'histogram'].)
            'x_fields': The names of the field(s) that can be used for the x-axis, as string or list of strings
            'y_fields': The name(s) of the field(s) that can be used for the y-axis, as string or list of strings
        :parameter apply_callback: A callable that will be used to build the figure template, as callable
            Note: Should be: tkDataGridWidget._add_graph(dlg_output)
        """
        # Call super classes' __init__
        dialog_title = 'Build Data Grid Figure'
        help_file_path = sysconfig.get_path('data') + '\\Help\\tkAppFramework\\BuildFigureDialog_HelpFile.md'
        super().__init__(parent, title = dialog_title, help_file = help_file_path,
                         dlg_input=dlg_input, apply_callback=apply_callback, log_level = logging.INFO)

    def _validate_dlg_input_dict(self, dlg_input={}):
        """
        Validate the dialog input dictionary. Assert if there are any issues.
        :parameter dlg_input: A dictionary of input parameters for the dialog, default is empty dict
        :return: None
        """
        super()._validate_dlg_input_dict(dlg_input)
        assert(isinstance(dlg_input['fig_types'], list))
        assert(all(isinstance(ft, str) for ft in dlg_input['fig_types']))
        assert(isinstance(dlg_input['x_fields'], list) or isinstance(dlg_input['x_fields'], str))
        if isinstance(dlg_input['x_fields'], list):
            assert(all(isinstance(xf, str) for xf in dlg_input['x_fields']))
        assert(isinstance(dlg_input['y_fields'], list) or isinstance(dlg_input['y_fields'], str))
        if isinstance(dlg_input['y_fields'], list):
            assert(all(isinstance(yf, str) for yf in dlg_input['y_fields']))
        return None

    def body(self, master):
        """
        Create dialog body.
        :parameter master: The parent tkinter window for the dialog
        :return: widget that should have initial focus
        This is an override of the base class method, and is called by the Dialog.__init__ method.
        """
        # Create an entry field for the type of figure to build
        self._lbl_figure_type = ttk.Label(self, text="Figure Type:")
        self._lbl_figure_type.pack(fill=tk.X, expand=True, anchor=tk.S, padx=5)
        self._ent_figure_type = tk.Entry(self)
        self._ent_figure_type.pack(fill=tk.X, expand=True, anchor=tk.N, padx=5)
        self._value_figure_type=tk.StringVar()
        self._value_figure_type.set(self._dlg_input['fig_types'][0])
        self._ent_figure_type['textvariable']=self._value_figure_type
        # Create an entry field for the x_field of the figure to build
        self._lbl_x_field = ttk.Label(self, text="X-Axis Field Name:")
        self._lbl_x_field.pack(fill=tk.X, expand=True, anchor=tk.S, padx=5)
        self._ent_x_field = tk.Entry(self)
        self._ent_x_field.pack(fill=tk.X, expand=True, anchor=tk.N, padx=5)
        self._value_x_field=tk.StringVar()
        self._value_x_field.set(self._dlg_input['x_fields'][0])
        self._ent_x_field['textvariable']=self._value_x_field
        # Create an entry field for the y_fields of the figure to build
        self._lbl_y_fields = ttk.Label(self, text="Y-Axis Field Name(s):")
        self._lbl_y_fields.pack(fill=tk.X, expand=True, anchor=tk.S, padx=5)
        self._ent_y_fields = tk.Entry(self)
        self._ent_y_fields.pack(fill=tk.X, expand=True, anchor=tk.N, padx=5)
        self._value_y_fields=tk.StringVar()
        self._value_y_fields.set(self._dlg_input['y_fields'][0])
        self._ent_y_fields['textvariable']=self._value_y_fields
        # Create an entry field for the symbol(s) / color(s) of the figure to build
        self._lbl_symbol_color = ttk.Label(self, text="Symbol(s) / Color(s):")
        self._lbl_symbol_color.pack(fill=tk.X, expand=True, anchor=tk.S, padx=5)
        self._ent_symbol_color = tk.Entry(self)
        self._ent_symbol_color.pack(fill=tk.X, expand=True, anchor=tk.N, padx=5)
        self._value_symbol_color=tk.StringVar()
        self._value_symbol_color.set('bo-')
        self._ent_symbol_color['textvariable']=self._value_symbol_color
        
        return self._ent_figure_type  # initial focus

    def _get_dialog_output_dict(self):
        """
        This method is an override of the base class method and is called by apply() to get the dialog output dictionary, which is then passed to the apply callback.
        :return: dlg_output, a dictionary of output results for the dialog, default is empty dictionary.
        """
        # Get the figure type from the entry field
        figure_type = self._value_figure_type.get()
        # Branch on figure type and get other fields as needed.
        # Get the values from the entry fields in the dialog, pack them into a dictionary, and call the apply callback with the dictionary.
        # dlg_output: A dictionary of output results for the dialog, default is empty dictionary.
        #   'fig_type': The type of figure requested to be built, as string (Must be from list ['scatter', 'bar', 'box', 'histogram'].)
        #   'x_field': The name of the field requested to be used for the x-axis, as string
        #   'y_fields': The name(s) of the field(s) requested to be used for the y-axis, as list of strings
        #   'symbol_color': The symbol(s) and or color(s) requested to be used for points/lines/bars, as list of strings
        dlg_output = {'fig_type': figure_type}
        if figure_type in ['scatter', 'bar', 'box', 'histogram']:
            match figure_type:
                case 'scatter':
                    dlg_output['x_field'] = self._value_x_field.get()
                    dlg_output['y_fields'] = self._comma_separated_string_to_list(self._value_y_fields.get())
                    dlg_output['symbol_color'] = self._comma_separated_string_to_list(self._value_symbol_color.get())
                case 'bar':
                    dlg_output['x_field'] = self._value_x_field.get()
                    dlg_output['y_fields'] = self._comma_separated_string_to_list(self._value_y_fields.get())
                    dlg_output['symbol_color'] = self._comma_separated_string_to_list(self._value_symbol_color.get())
                case 'box':
                    dlg_output['x_field'] = None
                    dlg_output['y_fields'] = self._comma_separated_string_to_list(self._value_y_fields.get())
                    dlg_output['symbol_color'] = None
                case 'histogram':
                    dlg_output['x_field'] = None
                    dlg_output['y_fields'] = self._comma_separated_string_to_list(self._value_y_fields.get())[0]
                    dlg_output['symbol_color'] = None
        else:
            dlg_output['x_field'] = None
            dlg_output['y_fields'] = None
            dlg_output['symbol_color'] = None
        return dlg_output

    def validate(self):
        '''
        Validate the data entered into the dialog.
        This method is called automatically to validate the data by tkinter.simpledialog.Dialog.ok(...).
        If this method returns 0, the dialog will not be destroyed.
        '''
        ret_val = super().validate()
        if ret_val == 0:
            return 0 # Validation failed in base clase.

        # Custom validation logic for the dialog data

        # TODO: Can the logic be simplified, for example to reduce the number of times showerror(...) is called.
        # TODO : Can the logic be simplified, for example to reduce the number of times y_fields is checked.

        # Get the figure type from the entry field
        figure_type = self._value_figure_type.get()
        if figure_type not in self._dlg_input['fig_types']:
            error_msg = f"Figure type '{figure_type}' is not in the allowed list of figure types: {self._dlg_input['fig_types']}"
            showerror(title='Build Data Grid Figure Error', message=error_msg, parent=self)
            return 0 # Custom validation failed: figure type not in allowed list.
        
        match figure_type:
            case 'scatter':
                x_field = self._value_x_field.get()
                if x_field not in self._dlg_input['x_fields']:
                    error_msg = f"X-axis field name '{x_field}' is not in the allowed list of X-axis field names: {self._dlg_input['x_fields']}"
                    showerror(title='Build Data Grid Figure Error', message=error_msg, parent=self)
                    return 0
                y_fields = self._comma_separated_string_to_list(self._value_y_fields.get())
                if len(y_fields) < 1:
                    error_msg = f"At least one Y-axis field name must be provided."
                    showerror(title='Build Data Grid Figure Error', message=error_msg, parent=self)
                    return 0
                for y_field in y_fields:
                    if y_field not in self._dlg_input['y_fields']:
                        error_msg = f"Y-axis field name '{y_field}' is not in the allowed list of Y-axis field names: {self._dlg_input['y_fields']}"
                        showerror(title='Build Data Grid Figure Error', message=error_msg, parent=self)
                        return 0
                symbol = self._comma_separated_string_to_list(self._value_symbol_color.get())
                if len(symbol) != len(y_fields):
                    error_msg = f"The number of symbols/colors must match the number of Y-axis fields."
                    showerror(title='Build Data Grid Figure Error', message=error_msg, parent=self)
                    return 0
                # TODO: Any possible validation for symbol/color? For now, just accept any string.
            case 'bar':
                x_field = self._value_x_field.get()
                if x_field not in self._dlg_input['x_fields']:
                    error_msg = f"X-axis field name '{x_field}' is not in the allowed list of X-axis field names: {self._dlg_input['x_fields']}"
                    showerror(title='Build Data Grid Figure Error', message=error_msg, parent=self)
                    return 0
                y_fields = self._comma_separated_string_to_list(self._value_y_fields.get())
                if len(y_fields) < 1:
                    error_msg = f"At least one Y-axis field name must be provided."
                    showerror(title='Build Data Grid Figure Error', message=error_msg, parent=self)
                    return 0
                for y_field in y_fields:
                    if y_field not in self._dlg_input['y_fields']:
                        error_msg = f"Y-axis field name '{y_field}' is not in the allowed list of Y-axis field names: {self._dlg_input['y_fields']}"
                        showerror(title='Build Data Grid Figure Error', message=error_msg, parent=self)
                        return 0
                colors = self._comma_separated_string_to_list(self._value_symbol_color.get())
                if len(colors) != len(y_fields):
                    error_msg = f"The number of symbols/colors must match the number of Y-axis fields."
                    showerror(title='Build Data Grid Figure Error', message=error_msg, parent=self)
                    return 0
                valid_colors = BASE_COLORS.keys()
                for color in colors:
                    if color not in valid_colors:
                        error_msg = f"Color '{color}' is not in the allowed list of colors: {valid_colors}"
                        showerror(title='Build Data Grid Figure Error', message=error_msg, parent=self)
                        return 0
            case 'box':
                y_fields = self._comma_separated_string_to_list(self._value_y_fields.get())
                if len(y_fields) < 1:
                    error_msg = f"At least one Y-axis field name must be provided."
                    showerror(title='Build Data Grid Figure Error', message=error_msg, parent=self)
                    return 0
                for y_field in y_fields:
                    if y_field not in self._dlg_input['y_fields']:
                        error_msg = f"Y-axis field name '{y_field}' is not in the allowed list of Y-axis field names: {self._dlg_input['y_fields']}"
                        showerror(title='Build Data Grid Figure Error', message=error_msg, parent=self)
                        return 0
            case 'histogram':
                y_field = self._comma_separated_string_to_list(self._value_y_fields.get())
                if len(y_field) != 1:
                    error_msg = f"Exactly one Y-axis field name must be provided."
                    showerror(title='Build Data Grid Figure Error', message=error_msg, parent=self)
                    return 0
                y_field=y_field[0]
                if y_field not in self._dlg_input['y_fields']:
                    error_msg = f"Y-axis field name '{y_field}' is not in the allowed list of Y-axis field names: {self._dlg_input['y_fields']}"
                    showerror(title='Build Data Grid Figure Error', message=error_msg, parent=self)
                    return 0

        return 1 # Validation passed

    def _comma_separated_string_to_list(self, s):
        """
        Utility method to convert a comma-separated string to a list of strings.
        :parameter s: The comma-separated string to convert, as string
        :return: A list of strings
        """
        return [item.strip() for item in s.split(',') if item.strip()]

