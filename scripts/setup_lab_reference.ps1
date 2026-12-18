<#
.SYNOPSIS
    Comandos PowerShell de referencia para la configuración y auditoría del laboratorio LABVPN
    (Windows Server 2025 RRAS IKEv2 + AD DS + AD CS + NPS/RADIUS + Firewall E3).
.NOTES
    Solo para uso en laboratorio virtualizado aislado (VMnet8/VMnet10).
    No contiene credenciales reales; sustituya <RADIUS_SECRET> antes de ejecutar.
#>

# ==============================================================================
# 1. AUDITORÍA CRIPTOGRÁFICA Y DE PARÁMETROS IPsec (P1)
# ==============================================================================
# En SRV-FS01 (servidor VPN RRAS):
Get-VpnServerIPsecConfiguration
Get-ChildItem Cert:\LocalMachine\My | Where-Object { $_.Subject -like "*vpn-labvpn*" } |
    Select-Object Subject, Issuer, @{N='SigAlg';E={$_.SignatureAlgorithm.FriendlyName}},
                  @{N='KeyBits';E={$_.PublicKey.Key.KeySize}}, NotBefore, NotAfter, Thumbprint

# En CLIENTE-01 (con túnel activo):
Get-VpnConnection -Name "VPN-LABVPN-EXP" | Select-Object Name, ServerAddress, TunnelType, AuthenticationMethod, EncryptionLevel, SplitTunneling
Get-NetIPsecMainModeSA  | Select-Object LocalEndpoint, RemoteEndpoint, CipherAlgorithm, HashAlgorithm, KeyModule, GroupId
Get-NetIPsecQuickModeSA | Select-Object LocalEndpoint, RemoteEndpoint, FirstTransformType, FirstIntegrityAlgorithm, PerfectForwardSecrecyGroup

# ==============================================================================
# 2. DELEGACIÓN RADIUS/NPS EN E2 (SRV-FS01 -> SRV-DC01)
# ==============================================================================
# En SRV-FS01:
# netsh ras aaaa set authentication provider=radius
# netsh ras aaaa set accounting provider=radius
# netsh ras aaaa add authserver name=192.168.10.10 secret=<RADIUS_SECRET>
# netsh ras aaaa add acctserver name=192.168.10.10 secret=<RADIUS_SECRET>
# Nota (Windows Server 2025 Build 26100 es-es): verificar en C:\Windows\System32\ias\ias.xml
# que msAuthProviderName no difiera en un espacio final del nombre del grupo RADIUS.

# ==============================================================================
# 3. PERFIL RESTRICTIVO DE CORTAFUEGOS EN E3 (SRV-FS01)
# ==============================================================================
# Activar perfiles con bloqueo entrante por defecto y registro de descartes (16 384 KB):
netsh advfirewall set allprofiles state on
netsh advfirewall set allprofiles firewallpolicy blockinbound,allowoutbound
netsh advfirewall set allprofiles logging filename "%SystemRoot%\System32\LogFiles\Firewall\pfirewall.log"
netsh advfirewall set allprofiles logging maxfilesize 16384
netsh advfirewall set allprofiles logging droppedconnections enable
netsh advfirewall set allprofiles logging allowedconnections disable

# Reglas WAN mínimas para IKEv2/IPsec (UDP 500, UDP 4500 y ESP Protocolo IP 50):
netsh advfirewall firewall add rule name="LABVPN_WAN_Allow_IKE_500"  dir=in action=allow protocol=UDP localport=500  localip=192.168.254.148 profile=any
netsh advfirewall firewall add rule name="LABVPN_WAN_Allow_NAT_4500" dir=in action=allow protocol=UDP localport=4500 localip=192.168.254.148 profile=any
netsh advfirewall firewall add rule name="LABVPN_WAN_Allow_ESP_50"   dir=in action=allow protocol=50                localip=192.168.254.148 profile=any

# Regla LAN restringida a la subred corporativa 192.168.10.0/24:
netsh advfirewall firewall add rule name="LABVPN_LAN_Allow_Internal" dir=in action=allow protocol=ANY localip=192.168.10.2 remoteip=192.168.10.0/24 profile=any

# ==============================================================================
# 4. VERIFICACIÓN DE MEMORIA, ROLES Y DIAL-IN AD (P2, P3, B5)
# ==============================================================================
# En SRV-FS01:
Get-CimInstance Win32_OperatingSystem | Select-Object TotalVisibleMemorySize, FreePhysicalMemory, TotalVirtualMemorySize, FreeVirtualMemory
Get-CimInstance Win32_PageFileUsage   | Select-Object Name, AllocatedBaseSize, CurrentUsage, PeakUsage
Get-WindowsFeature | Where-Object Installed | Select-Object Name, DisplayName

# En SRV-DC01:
# Get-ADUser -Identity Betzabeth -Properties msNPAllowDialin | Select-Object SamAccountName, Enabled, msNPAllowDialin
# Get-ADUser -Identity Narcisa   -Properties msNPAllowDialin | Select-Object SamAccountName, Enabled, msNPAllowDialin
