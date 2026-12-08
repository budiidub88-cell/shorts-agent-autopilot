Option Explicit

Dim args, i, arg, cmd, shell, fso, psDefault
Set args = WScript.Arguments
Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

If fso.FolderExists("C:\ShortsAgent") Then
    shell.CurrentDirectory = "C:\ShortsAgent"
End If

psDefault = shell.ExpandEnvironmentStrings("%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe")

If args.Count > 0 Then
    cmd = ""
    For i = 0 To args.Count - 1
        arg = CStr(args(i))
        If i = 0 And (LCase(arg) = "powershell" Or LCase(arg) = "powershell.exe") Then
            If fso.FileExists(psDefault) Then
                arg = psDefault
            End If
        End If
        If InStr(arg, " ") > 0 And Left(arg, 1) <> """" Then
            arg = """" & arg & """"
        End If
        cmd = cmd & arg & " "
    Next

    cmd = Trim(cmd)
    On Error Resume Next
    shell.Run cmd, 0, False
    If Err.Number <> 0 Then
        Dim logFile
        Set logFile = fso.OpenTextFile("C:\ShortsAgent\silent_runner_error.log", 8, True)
        logFile.WriteLine Now & " | Err 0x" & Hex(Err.Number) & " | " & Err.Description & " | CMD: " & cmd
        logFile.Close
        Err.Clear
    End If
    On Error GoTo 0
End If
