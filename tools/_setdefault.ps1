param([switch]$List, [string]$Set = "")
$ErrorActionPreference = "Stop"
$src = @"
using System;
using System.Runtime.InteropServices;

[StructLayout(LayoutKind.Sequential)]
public struct PROPERTYKEY { public Guid fmtid; public int pid; }

[StructLayout(LayoutKind.Explicit)]
public struct PROPVARIANT { [FieldOffset(0)] public short vt; [FieldOffset(8)] public IntPtr p; }

[ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")]
public class MMDeviceEnumeratorComObject { }

[Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IMMDeviceEnumerator {
    int EnumAudioEndpoints(int dataFlow, int stateMask, out IMMDeviceCollection ppDevices);
    int GetDefaultAudioEndpoint(int dataFlow, int role, out IMMDevice ppDevice);
    int GetDevice(string id, out IMMDevice ppDevice);
}

[Guid("0BD7A1BE-7A1A-44DB-8397-CC5392387B5E"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IMMDeviceCollection {
    int GetCount(out int pcDevices);
    int Item(int nDevice, out IMMDevice ppDevice);
}

[Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IMMDevice {
    int Activate(ref Guid iid, int dwClsCtx, IntPtr pActivationParams, [MarshalAs(UnmanagedType.IUnknown)] out object ppInterface);
    int OpenPropertyStore(int stgmAccess, out IPropertyStore ppProperties);
    int GetId([MarshalAs(UnmanagedType.LPWStr)] out string ppstrId);
    int GetState(out int pdwState);
}

[Guid("886D8EEB-8CF2-4446-8D02-CDBA1DBDCF99"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IPropertyStore {
    int GetCount(out int cProps);
    int GetAt(int iProp, out PROPERTYKEY pkey);
    int GetValue(ref PROPERTYKEY key, out PROPVARIANT pv);
}

[Guid("568B9108-44BF-40B4-9006-86AFE5B5A620"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IPolicyConfigVista {
    int GetMixFormat(string pszDeviceName, IntPtr ppFormat);
    int GetDeviceFormat(string pszDeviceName, bool bDefault, IntPtr ppFormat);
    int SetDeviceFormat(string pszDeviceName, IntPtr pEndpointFormat, IntPtr mixFormat);
    int GetProcessingPeriod(string pszDeviceName, bool bDefault, IntPtr pmftDefaultPeriod, IntPtr pmftMinimumPeriod);
    int SetProcessingPeriod(string pszDeviceName, IntPtr pmftPeriod);
    int GetShareMode(string pszDeviceName, IntPtr pMode);
    int SetShareMode(string pszDeviceName, IntPtr mode);
    int GetPropertyValue(string pszDeviceName, bool bFxStore, IntPtr key, IntPtr pv);
    int SetPropertyValue(string pszDeviceName, bool bFxStore, IntPtr key, IntPtr pv);
    int SetDefaultEndpoint(string pszDeviceName, int role);
    int SetEndpointVisibility(string pszDeviceName, bool bVisible);
}

[ComImport, Guid("294935CE-F637-4E7C-A41B-AB255460B862")]
public class CPolicyConfigClient { }

public class AudioSwitch {
    static PROPERTYKEY PKEY_FriendlyName = new PROPERTYKEY {
        fmtid = new Guid("a45c254e-df1c-4efd-8020-67d146a850e0"), pid = 14 };

    static string Name(IMMDevice d) {
        IPropertyStore ps; d.OpenPropertyStore(0, out ps);
        PROPVARIANT pv; ps.GetValue(ref PKEY_FriendlyName, out pv);
        return pv.p == IntPtr.Zero ? "?" : Marshal.PtrToStringUni(pv.p);
    }

    public static string[] List() {
        var en = (IMMDeviceEnumerator)(new MMDeviceEnumeratorComObject());
        IMMDeviceCollection col;
        en.EnumAudioEndpoints(0, 1, out col);
        int n; col.GetCount(out n);
        var res = new string[n];
        for (int i = 0; i < n; i++) {
            IMMDevice d; col.Item(i, out d);
            string id; d.GetId(out id);
            res[i] = id + " | " + Name(d);
        }
        return res;
    }

    public static string Current() {
        var en = (IMMDeviceEnumerator)(new MMDeviceEnumeratorComObject());
        IMMDevice d; en.GetDefaultAudioEndpoint(0, 1, out d);
        string id; d.GetId(out id);
        return id + " | " + Name(d);
    }

    public static void Set(string devId) {
        var pc = (IPolicyConfigVista)(new CPolicyConfigClient());
        for (int role = 0; role < 3; role++) pc.SetDefaultEndpoint(devId, role);
    }
}
"@
Add-Type -TypeDefinition $src

if ($List) {
    [AudioSwitch]::List() | ForEach-Object { $_ }
    "DEFAULT_NOW: " + [AudioSwitch]::Current()
    exit
}

if ($Set -ne "") {
    $hit = [AudioSwitch]::List() | Where-Object { $_ -like "*$Set*" } | Select-Object -First 1
    if (-not $hit) { "not found: $Set"; exit 1 }
    $id = $hit.Split("|")[0].Trim()
    [AudioSwitch]::Set($id)
    Start-Sleep -Milliseconds 400
    "DEFAULT_NOW: " + [AudioSwitch]::Current()
}