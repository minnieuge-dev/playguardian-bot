Set WshShell = CreateObject("WScript.Shell")
' Get the directory of the current script
strPath = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
WshShell.CurrentDirectory = strPath

' Run main.py using pythonw (no window)
' 0 = Hide window, False = Don't wait for completion
WshShell.Run "pythonw.exe main.py", 0, False
