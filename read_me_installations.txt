Multi-Engine Subdomain Scanner: Windows Installation Guide
This guide provides step-by-step instructions for manually installing and configuring all five subdomain enumeration engines required to power the scanner on a Windows system.

Prerequisites
Before setting up the tools, ensure you have Python and Go installed on your machine:

Python 3.x: Installed and configured in your system environment variables.

Go (Golang): Download and install the official Windows installer from https://go.dev/dl/

Step 1: Create Your Working Directories
Open a PowerShell window as an Administrator and create the custom directory where some of our standalone binaries will live:

PowerShell
New-Item -ItemType Directory -Force -Path "C:\Tools"
Step 2: Download and Install the 5 Recon Engines
Because network firewalls or automated package managers can sometimes drop connections, the most reliable approach is downloading the pre-compiled Windows files directly through your web browser and placing them into their designated system paths.

1. Findomain
Download: Open your browser and download https://github.com/Findomain/Findomain/releases/latest/download/findomain-windows.exe.zip

Installation: Extract the zip file, copy the executable inside, and paste it into C:\Tools\

Rename: Make sure the file is named exactly findomain.exe

2. Subfinder
Download: Go to https://github.com/projectdiscovery/subfinder/releases and download the subfinder_X.X.X_windows_amd64.zip file.

Installation: Extract the zip file, locate the subfinder.exe binary, and paste it into your Go binary path: C:\Users\HP\go\bin\

3. Assetfinder
Download: Go to https://github.com/tomnomnom/assetfinder/releases and download the assetfinder-windows-amd64.zip package.

Installation: Extract the zip file, locate assetfinder.exe, and paste it into C:\Users\HP\go\bin\

4. Chaos Client
Download: Go to https://github.com/projectdiscovery/chaos-client/releases and download the chaos-client_X.X.X_windows_amd64.zip archive.

Installation: Extract the zip file, locate chaos.exe, and paste it into C:\Users\HP\go\bin\

5. OWASP Amass
Download: Go to https://github.com/owasp-amass/amass/releases and download the amass_Windows_amd64.zip package.

Installation: Extract the zip file, locate the amass.exe executable inside the extracted folder, and paste it into C:\Users\HP\go\bin\

Step 3: Register Environment System Paths
To allow Python and Windows to execute these tools from any folder on the computer, you must explicitly tell Windows where they reside.

Run the following command in your PowerShell terminal to add both paths to your User Environment Variables permanently:

PowerShell
[Environment]::SetEnvironmentVariable("Path", $env:Path + ";C:\Tools;C:\Users\HP\go\bin", "User")
Step 4: Verify Your Installation
To force Windows to load your newly assigned system paths, completely close your current PowerShell window and open a brand-new one.

Run these five verification commands sequentially. Every tool must respond successfully with its version details or usage parameters:

PowerShell
# 1. Test Findomain
C:\Tools\findomain.exe -V

# 2. Test Assetfinder
assetfinder -h

# 3. Test Subfinder
subfinder -version

# 4. Test Chaos Client
chaos -version

# 5. Test OWASP Amass
amass version
Step 5: Install Python Project Libraries
Navigate into your project application folder, activate your Python virtual environment if you use one, and install Flask and the requests validation modules:

PowerShell
pip install Flask requests