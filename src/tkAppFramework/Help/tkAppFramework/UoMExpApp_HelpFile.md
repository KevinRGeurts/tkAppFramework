# Units of Measurement Exploer Application Help

This content is generally applicable to the Units of Measurement (UoM) Explorer Application, regardless of which UoM System it is viewing. This application has the following use cases:

1. View the available unit group IDs, unit IDs, and unit names available in a Units of Measurement System. This use case is most valuable to an application developer who needs to discover the correct values to use in the application's code.
2. Convert values for any unit group from one unit to another. This use case is a calculator tool useful for any user interested in units of measurement and unit conversions.
3. View, create, or update exlcuded units files. This enable an application developer or an application user to control the unit IDs that are presented within an application.

## Menu bar Usage:

1. To load an excluded units file, select File | Open... from the menu bar. The list of excluded units in the loaded file will be applied to the "Excluded?" field in the UoM Data Grid.
2. To Save the units that currently have their "Excluded?" field checked in the UoM Data Grid to the currently opened excluded units file, select File | Save from the menu bar.
3. To Save the units that currently have their "Excluded?" field checked in the UoM Data Grid to a new excluded units file, select File | Save As... from the menu bar.
4. To exit the application, select File | Exit from the menu bar.a
5. To view this help content, select Help | View Help... from the menu bar.
6. To see information about the application, select Help | About... from the menu bar.

Note that for this application, no units are actually excluded from the UoM Converter or the UoM Data Grid.

## Select Unit Group list:

This list contains all unit group IDs that are available in the UoM System. Selecting from this list will update the content in the UoM Converter and the UoM Data Grid.

## UoM Converter data grid:

Select the units of the From and To fields in the data grid and enter a value in the From field. That value will be converted and displayed in the To field. To learn how to select units for the fields,
right-click on the data grid and select Help On Data Grid.

## UoM Data Grid:

This widget displays the unit IDs and unit names that are availalbe for the unit group ID selected from the Select Unit Group list. It also shows if a unit ID is excluded according to the currently loaded
excluded units file. It allows changes to be made to which units are excluded so that the excluded units file can be updated or a new one can be created.

Excluded units will have the "Excluded?" field checked. Note that for this application, no units are actually excluded from the UoM Converter or the UoM Data Grid. The function of the "Excluded?" field is
for viewing/changing content in excluded units files.