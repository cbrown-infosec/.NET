"""Python wrapper for a PowerShell script that updates the
Microsoft .NET Framework and optionally emails the results.

The PowerShell script is embedded as a multi-line string and executed
through the system's PowerShell executable.  The default behaviour is to
look for updates to .NET Framework 4.8 and install them if available.

A simple `run()` function is provided for programmatic invocation.  It
returns a dictionary containing the standard output and return code from
the PowerShell process.  Command‑line arguments are currently ignored but
could be extended in the future for custom email addresses, subjects, etc.

Example::

    from .NETUpdater import run
    result = run()
    print(result['stdout'])

"""

import subprocess
import sys


def run():
    """Execute the embedded PowerShell script and return the result.

    Returns
    -------
    dict
        Contains the keys ``stdout`` (decoded output string) and
        ``returncode`` (integer exit status).
    """
    result = {}
    # if len(sys.argv) > 1:
    #     ProgramName = sys.argv[1]

    # Define the PowerShell script as a multi-line string
    powershell_script = r'''
Param(
[string]$ToEmail = "YourEmail@somewhere.com", #Email address to send to
[string]$Sub = "Software: .NET Update" #Subject line
)

# Define global variables
$CompIdent = " on Computer: $env:COMPUTERNAME" #Create identity string for debug email 
$FromEmail = "YourEmail@somewhere.com" #Default email address to send from
$SMTP = "smtp.mailserver.local" #Mail server 
$Port = 25  #Mail port
$MsgBody = "" #Empty Message Body

Function CallMail($Subject, $Body){
#This function allows the script to email progress of the script as it is processed.
    Send-MailMessage -To $ToEmail `
    -Body $Body `
    -From $FromEmail `
    -Subject $Subject `
    -SmtpServer $SMTP `
    -Port $Port
}

# Check if the .NET Framework is installed
if (!(Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full")) {
    Write-Output ".NET Framework is not installed"
    $MsgBody = ".NET Framework is not installed"
}

# Check the current version of the .NET Framework
$dotNetVersion = (Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full").Version
Write-Output "Current .NET Framework version: $dotNetVersion"
$MsgBody = $MsgBody + "Current .NET Framework version: $dotNetVersion"

# Check if an update is available
$updateSession = New-Object -ComObject Microsoft.Update.Session
$updateSearcher = $updateSession.CreateUpdateSearcher()
$searchResult = $updateSearcher.Search("IsInstalled=0 and Type='Software'").Updates | Where-Object {$_.Title -like '*Microsoft .NET Framework 4.8*'}

if ($searchResult.Count -eq 0) {
    Write-Output ".NET Framework is up to date"
    $MsgBody = $MsgBody + ".NET Framework is up to date"
} else {
    Write-Output "Updating .NET Framework to version 4.8"
    $MsgBody = $MsgBody + "Updating .NET Framework to version 4.8"

    # Install the update
    $updateInstaller = $updateSession.CreateUpdateInstaller()
    $updateInstaller.Updates = $searchResult
    $installationResult = $updateInstaller.Install()

    # Check the result of the installation
    if ($installationResult.ResultCode -eq 2) {
        Write-Output ".NET Framework update successful"
        $MsgBody = $MsgBody + ".NET Framework update successful"
    } else {
        Write-Output "Error while updating .NET Framework"
        $MsgBody = $MsgBody + "Error while updating .NET Framework"
    }
}

CallMail $($Sub + $CompIdent) $MsgBody #Send email message with logs attached
'''
    # Execute the PowerShell script
    process_result = subprocess.run(['powershell', '-executionpolicy', 'bypass', '-command', powershell_script], capture_output=True)
    
    # Populate the result dictionary
    result['stdout'] = process_result.stdout.decode()
    result['returncode'] = process_result.returncode

    return result