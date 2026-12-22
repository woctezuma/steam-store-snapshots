# Steam Store Snapshots

This repository contains data snapshots of the list of apps on the Steam store.

## Data

Data can be fetched from the following API interfaces:
-   `ISteamApps`
-   `IStoreService`

### `ISteamApps`

> [!WARNING]
> As of November 25, 2025, this API is [deprecated][steam-web-api-deprecated], because it "can no longer scale to the number of items available on Steam".

![Illustration for ISteamApps][illustration-ISteamApps]

A request is made to the following endpoint:

> `https://api.steampowered.com/ISteamApps/GetAppList/v2/?`

`ISteamApps` does not require any argument.

### `IStoreService`

![Illustration for IStoreService][illustration-IStoreService]

A request is made to the following endpoint:

> `https://api.steampowered.com/IStoreService/GetAppList/v1/?key=is_here_but_hidden&max_results=50000`

`IStoreService` should be called with the following arguments:
-   `key=is_here_but_hidden`: your access key,
-   `max_results=50000`: the number of apps to return at a time. Max is 50k.

Your access key is **secret**, and can be:
-   either your WebAPI key,
-   or your OAuth access token.

Please refer to the explanation below to figure out your secret key:

![Illustration for the secret key][illustration-secret-key]

## Usage

An example script `main.py` is provided to load JSON data.
It can be run as follows:
```bash
python main.py
```

Output:
```
[ISteamApps] #apps = 116635
[IStoreService] #apps = 54037
[merged] #unique appIDs = 116726
```

It also exports lists of appIDs:
-   `data/ISteamApps_app_ids.txt`: appIDs from `ISteamApps`,
-   `data/IStoreService_app_ids.txt`: appIDs from `IStoreService`,
-   `data/all_app_ids.txt`: merged appIDs from both interfaces, deduplicated and sorted.

Depending on the API interface, the data snapshots are different.
As of May 29, 2021:
-   `ISteamApps` retrieves about 117k apps (116,635),
-   `IStoreService` retrieves about 54k apps (54,037).

The discrepancy is likely due to the fact that:
-   `ISteamApps` retrieves games, DLC, software items, hardware, videos and series,
-   `IStoreService` only retrieves games (if used with the default request arguments).

## Fetching new snapshots

A script `fetch.py` is provided to refresh the JSON snapshots from the API.
It uses only the Python standard library.

For `IStoreService`, set your access key as an environment variable:
```bash
export STEAM_API_KEY="your_access_key"
```

Then run:
```bash
python fetch.py
```

Options:
-   `--interface {ISteamApps,IStoreService,all}`: which interface to fetch (default: `all`). Note that `ISteamApps/GetAppList` is deprecated,
-   `--max-results <int>`: number of apps per `IStoreService` page (default: 50000, the maximum).

Pagination is handled with the `last_appid` cursor and the `have_more_results` flag.
Each page is written to `data/IStoreService.json`, `data/IStoreService_page_2.json`, etc.,
and stale page files from a previous fetch are removed.

## Tests

Tests validate the JSON snapshot schema and check that `main.py` runs end-to-end:
```bash
python -m unittest discover -s tests -v
```

They are also run automatically by the GitHub Actions workflow defined in `.github/workflows/tests.yml`.

## Unofficial API: GameDataCrunch

[GameDataCrunch][gdc-website] provides an unofficial API to retrieve the list of apps on the Steam store.

It can be an alternative if you don't have an access key for the official API.

A Python package [`gamedatacrunch`][gdc-github] is available on [PyPI][gdc-pypi].

## References

-   Official API:
    - [`ISteamApps` interface][steam-web-api-ISteamApps]
    - [`IStoreService` interface][steam-web-api-IStoreService]
    - [Steam Web API Documentation][steam-web-api-documentation]
-   Unofficial API:
    - Website: [GameDataCrunch][gdc-website]
    - Python package: [`gamedatacrunch`][gdc-github]@[PyPI][gdc-pypi]

[gdc-website]: <https://www.gamedatacrunch.com/>
[gdc-github]: <https://github.com/woctezuma/gamedatacrunch>
[gdc-pypi]: <https://pypi.org/project/gamedatacrunch/>

[steam-web-api-ISteamApps]: <https://steamapi.xpaw.me/#ISteamApps/GetAppList>
[steam-web-api-IStoreService]: <https://steamapi.xpaw.me/#IStoreService/GetAppList>
[steam-web-api-documentation]: <https://steamapi.xpaw.me/>
[steam-web-api-deprecated]: <https://partner.steamgames.com/doc/webapi/isteamapps?language=english>

[illustration-ISteamApps]: <https://raw.githubusercontent.com/wiki/woctezuma/steam-store-snapshots/img/ISteamApps.png>
[illustration-IStoreService]: <https://raw.githubusercontent.com/wiki/woctezuma/steam-store-snapshots/img/IStoreService.png>
[illustration-secret-key]: <https://raw.githubusercontent.com/wiki/woctezuma/steam-store-snapshots/img/doc.png>
