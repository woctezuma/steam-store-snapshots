import argparse
import json
import os
import sys
import urllib.parse
import urllib.request

DATA_DIR = "data"
MAX_RESULTS = 50000


def fetch_json(url):
    with urllib.request.urlopen(url) as response:
        return json.load(response)


def snapshot_fname(api_interface_name, page_no):
    file_suffix = "" if page_no == 1 else f"_page_{page_no}"
    return f"{DATA_DIR}/{api_interface_name}{file_suffix}.json"


def write_snapshot(api_interface_name, page_no, data):
    fname = snapshot_fname(api_interface_name, page_no)
    with open(fname, "w", encoding="utf8") as f:
        json.dump(data, f, indent=4)
    print(f"Wrote {fname}")


def remove_stale_snapshots(api_interface_name, num_pages):
    page_no = num_pages + 1
    while os.path.exists(snapshot_fname(api_interface_name, page_no)):
        fname = snapshot_fname(api_interface_name, page_no)
        os.remove(fname)
        print(f"Removed stale {fname}")
        page_no += 1


def fetch_isteamapps():
    url = "https://api.steampowered.com/ISteamApps/GetAppList/v2/?"
    data = fetch_json(url)
    write_snapshot("ISteamApps", 1, data)
    remove_stale_snapshots("ISteamApps", 1)
    return data["applist"]["apps"]


def fetch_istoreservice(api_key, max_results):
    base_url = "https://api.steampowered.com/IStoreService/GetAppList/v1/"
    app_list = []
    last_appid = None
    page_no = 1

    while True:
        params = {"key": api_key, "max_results": max_results}
        if last_appid is not None:
            params["last_appid"] = last_appid
        url = f"{base_url}?{urllib.parse.urlencode(params)}"

        data = fetch_json(url)
        write_snapshot("IStoreService", page_no, data)

        page_apps = data["response"]["apps"]
        app_list.extend(page_apps)

        if not data["response"].get("have_more_results"):
            break

        last_appid = data["response"].get("last_appid", page_apps[-1]["appid"])
        page_no += 1

    remove_stale_snapshots("IStoreService", page_no)
    return app_list


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Fetch snapshots of the Steam store app list."
    )
    parser.add_argument(
        "--interface",
        choices=["ISteamApps", "IStoreService", "all"],
        default="all",
        help="API interface to fetch (default: all). "
        "Note: ISteamApps/GetAppList is deprecated.",
    )
    parser.add_argument(
        "--max-results",
        type=int,
        default=MAX_RESULTS,
        help=f"Number of apps per IStoreService page (max {MAX_RESULTS}).",
    )
    args = parser.parse_args()

    if args.interface in ("ISteamApps", "all"):
        apps = fetch_isteamapps()
        print(f"[ISteamApps] #apps = {len(apps)}")

    if args.interface in ("IStoreService", "all"):
        api_key = os.environ.get("STEAM_API_KEY")
        if not api_key:
            sys.exit(
                "Error: set the STEAM_API_KEY environment variable to your "
                "Steam WebAPI key or OAuth access token."
            )
        apps = fetch_istoreservice(api_key, args.max_results)
        print(f"[IStoreService] #apps = {len(apps)}")
