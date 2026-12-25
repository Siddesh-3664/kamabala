$ErrorActionPreference = 'Continue'
Write-Host '=== CPU ==='
Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors | Format-List
Write-Host '=== RAM ==='
Get-CimInstance Win32_PhysicalMemory | Select-Object Manufacturer,Capacity,Speed | Format-Table
Write-Host '=== GPU ==='
Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion,AdapterRAM | Format-Table
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) { nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv }
Write-Host '=== Storage ==='
Get-PhysicalDisk | Select-Object FriendlyName,MediaType,Size | Format-Table
Get-PSDrive -PSProvider FileSystem | Select-Object Name,Used,Free | Format-Table
Write-Host '=== Tools on PATH ==='
foreach ($tool in @('git','git-lfs','python','blender','adb','codex')) { Get-Command $tool -ErrorAction SilentlyContinue | Select-Object Name,Source }
Write-Host '=== Unity Hub editors (default path only) ==='
Get-ChildItem "$env:ProgramFiles\Unity\Hub\Editor" -ErrorAction SilentlyContinue | Select-Object Name,FullName
