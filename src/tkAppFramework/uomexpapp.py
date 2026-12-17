"""
This module defines the UoMExplorerApp class, which is a concrete implementation of tkApp for a Units of Measurement (UoM) System viewer application.

Exported Classes:
    UoMExplorerApp -- Concrete implementation of tkApp for a Units of Measurement (UoM) System viewer application.

Exported Exceptions:
    None    
 
Exported Functions:
    None

Scripting:
    To run the PandasDataFrameViewerApp, execute this module as the main program. This will create an instance of the PandasDataFrameViewerApp and start its event loop.

Logging:
    The PandasDataFrameViewerApp class sets up a dedicated logger named 'pdfv_app_logger' to handle logging for the application. 
    The logging level can be configured during initialization. As set up, the logger is configured to output log messages
    to stderr via a StreamHandler.
"""


# standard imports
import tkinter as tk
import logging
import sysconfig

# local imports
from tkAppFramework.tkApp import AppAboutInfo, tkApp
from tkAppFramework.uomexpmodel import UoMExplorerModel
from tkAppFramework.uomexpviewmgr import UoMExplorerViewManager
from tkAppFramework.standard_uom_sys_adapter import StandardUoMSysAdapter
from tkAppFramework.uomsysadapter import UoMSysAdapter


class UoMExplorerApp(tkApp):
    """
    Class represents a Units of Measurement (UoM) System viewer application built using tkinter, leveraging tkApp framework.
    """
    def __init__(self, parent, uom_sys = StandardUoMSysAdapter(), log_level = logging.INFO) -> None:
        """
        :parameter parent: The top-level tkinter widget, typically the return value from tkinter.Tk()
        :parameter uom_sys: The Units of Measurement system adapter to use/view, as UoMSysAdapter object
        :param log_level: The logging level to set for the logger, e.g., logging.DEBUG, logging.INFO, etc.
        """
        assert(isinstance(uom_sys, UoMSysAdapter))
        self._uom = uom_sys
        help_file_path = sysconfig.get_path('data') + '\\Help\\tkAppFramework\\UoMExpApp_HelpFile.md'
        menu_dictionary = {'File':{'Open...':self.onFileOpen, 'Save':self.onFileSave, 'Save As...':self.onFileSaveAs, 'Exit':self.onFileExit}, \
                           'Help':{'View Help...':self.onViewHelp,'About...':self.onHelpAbout}}
        info = AppAboutInfo(name='Units of Measurement Explorer', version='1.0.0', copyright='2026', author='Kevin R. Geurts',
                            license='MIT License', source='https://github.com/KevinRGeurts/tkAppFramework',
                            help_file=help_file_path)
        super().__init__(parent, title="Units of Measurement Explorer", menu_dict=menu_dictionary, app_info=info,
                         file_types=[('CSV file', '*.csv')], log_level=log_level)

        # For now, disable File | Save and File | Save As menu items.
        # self._menuConfigDict['File'][0].entryconfig(self._menuConfigDict['File'][1]['Save'][1], state=tk.DISABLED)
        # self._menuConfigDict['File'][0].entryconfig(self._menuConfigDict['File'][1]['Save As...'][1], state=tk.DISABLED)


    def _createViewManager(self):
        """
        Factory method to create the view manager for the app.
        :return: The view manager for the app, PandasDataFrameViewManager object
        """
        return UoMExplorerViewManager(self)

    def _createModel(self):
        """
        Factory method to create the model for the app.
        :return: The model for the app, UoMExplorerModel object
        """
        return UoMExplorerModel(self._uom)

    def _setup_logging(self, log_level=logging.INFO):
        """
        This method extends tkApp._setup_logging to configure logging specifically for the metronome app.
        :param log_level: The logging level to set for the logger, e.g., logging.DEBUG, logging.INFO, etc.
        :return: None
        """
        super()._setup_logging(log_level)
        
        # Create a logger with name 'uomexp_app_logger'. This is NOT the root logger, which is one level up from here, and has no name.
        logger = logging.getLogger('uomexp_app_logger')
        # This is the threshold level for the logger itself, before it will pass to any handlers, which can have their own threshold.
        # Should be able to control here what the stream handler receives and thus what ends up going to stderr.
        # Use this key for now:
        #   DEBUG = debug messages sent to this logger will end up on stderr
        #   INFO = info messages sent to this logger will end up on stderr
        logger.setLevel(log_level)
        # Set up this highest level below root logger with a stream handler
        sh = logging.StreamHandler()
        # Set the threshold for the stream handler itself, which will come into play only after the logger threshold is met.
        sh.setLevel(log_level)
        # Add the stream handler to the logger
        logger.addHandler(sh)
            
        return None


if __name__ == '__main__':
    # Get Tcl interpreter up and running and get the root widget
    root = tk.Tk()
    # Create the app
    app = UoMExplorerApp(root)
    # Start the app's event loop running
    app.mainloop()
