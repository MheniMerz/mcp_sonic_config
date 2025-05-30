from mcp.server.fastmcp import FastMCP

import requests
from requests.auth import HTTPBasicAuth
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def configure_interface_ip(device_ip: str, username: str, password: str, portname: str, ip_prefix: str) -> dict:
    """
    Configure an IP address on a SONiC interface using RESTCONF and INTERFACE_IPADDR_LIST.

    Parameters:
    - device_ip: Management IP of the SONiC device
    - username: RESTCONF username
    - password: RESTCONF password
    - portname: Interface name (e.g., 'Ethernet0')
    - ip_prefix: IP address with prefix (e.g., '10.10.10.200/24')

    Returns:
    - A dictionary with operation status and message
    """
    url = f"https://{device_ip}/restconf/data/sonic-interface:sonic-interface/INTERFACE/INTERFACE_IPADDR_LIST"
    headers = {
        "Content-Type": "application/yang-data+json",
        "Accept": "application/yang-data+json"
    }
    payload = {
        "sonic-interface:INTERFACE_IPADDR_LIST": [
            {
                "portname": portname,
                "ip_prefix": ip_prefix
            }
        ]
    }

    try:
        response = requests.put(
            url,
            headers=headers,
            json=payload,
            auth=HTTPBasicAuth(username, password),
            verify=False
        )
        if response.status_code in [200, 201, 204]:
            return {
                "status": "success",
                "message": f"IP {ip_prefix} configured on {portname}"
            }
        else:
            return {
                "status": "error",
                "message": f"Failed with code {response.status_code}, response: {response.text}"
            }
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "message": f"Request failed: {str(e)}"
        }
    

def get_interface_ip_addresses(device_ip: str, username: str, password: str) -> dict:
    """
    Retrieves IP addresses assigned to interfaces from a SONiC device using RESTCONF.

    Parameters:
    - device_ip: Management IP of the SONiC device.
    - username: Username for RESTCONF authentication.
    - password: Password for RESTCONF authentication.

    Returns:
    - Dictionary mapping interface names to a list of assigned IP prefixes.
    """
    url = f"https://{device_ip}/restconf/data/sonic-interface:sonic-interface"
    headers = {"Accept": "application/yang-data+json"}
    auth = HTTPBasicAuth(username, password)

    try:
        response = requests.get(url, headers=headers, auth=auth, verify=False)

        if response.status_code != 200:
            return {
                "status": "error",
                "message": f"Failed to fetch data. Code: {response.status_code}, Response: {response.text}"
            }

        data = response.json()
        ip_entries = data.get("sonic-interface:sonic-interface", {}).get("INTERFACE", {}).get("INTERFACE_IPADDR_LIST", [])

        result = {}
        for entry in ip_entries:
            portname = entry.get("portname")
            ip_prefix = entry.get("ip_prefix")
            if portname and ip_prefix:
                result.setdefault(portname, []).append(ip_prefix)

        return {"status": "success", "interfaces": result}

    except requests.exceptions.RequestException as e:
        return {"status": "error", "message": str(e)}

