import json


def load_data(api_interface_name):
    app_list = []
    page_no = 1

    while True:
        file_suffix = "" if page_no == 1 else f"_page_{page_no}"
        fname = f"data/{api_interface_name}{file_suffix}.json"

        with open(fname, "r", encoding="utf8") as f:
            data = json.load(f)

        if api_interface_name == "ISteamApps":
            app_list.extend(data["applist"]["apps"])
            have_more_results = False
        else:
            app_list.extend(data["response"]["apps"])
            have_more_results = data["response"].get("have_more_results", False)

        if not have_more_results:
            break

        page_no += 1

    print(f"[{api_interface_name}] #apps = {len(app_list)}")

    return app_list


def save_app_ids(app_ids, fname):
    with open(fname, "w", encoding="utf8") as f:
        for app_id in app_ids:
            f.write(f"{app_id}\n")


if __name__ == "__main__":
    app_list_ISA = load_data(api_interface_name="ISteamApps")
    app_list_ISS = load_data(api_interface_name="IStoreService")

    save_app_ids(
        [app["appid"] for app in app_list_ISA], "data/ISteamApps_app_ids.txt"
    )
    save_app_ids(
        [app["appid"] for app in app_list_ISS], "data/IStoreService_app_ids.txt"
    )

    all_app_ids = sorted(
        {app["appid"] for app in app_list_ISA} | {app["appid"] for app in app_list_ISS}
    )
    save_app_ids(all_app_ids, "data/all_app_ids.txt")
    print(f"[merged] #unique appIDs = {len(all_app_ids)}")
