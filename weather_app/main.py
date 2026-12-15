import flet as ft
import requests

AREA_URL = "http://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"

# 天気コード -> (アイコンのファイル名, 天気の文字)
# アイコンは assets/weather/ に入っているものを使う
TELOPS = {
    "100": ("100", "晴"), "101": ("101", "晴時々曇"), "102": ("102", "晴一時雨"),
    "103": ("102", "晴時々雨"), "104": ("104", "晴一時雪"), "105": ("104", "晴時々雪"),
    "106": ("102", "晴一時雨か雪"), "107": ("102", "晴時々雨か雪"), "108": ("102", "晴一時雨か雷雨"),
    "110": ("110", "晴後時々曇"), "111": ("110", "晴後曇"), "112": ("112", "晴後一時雨"),
    "113": ("112", "晴後時々雨"), "114": ("112", "晴後雨"), "115": ("115", "晴後一時雪"),
    "116": ("115", "晴後時々雪"), "117": ("115", "晴後雪"), "118": ("112", "晴後雨か雪"),
    "119": ("112", "晴後雨か雷雨"), "120": ("102", "晴朝夕一時雨"), "121": ("102", "晴朝の内一時雨"),
    "122": ("112", "晴夕方一時雨"), "123": ("100", "晴山沿い雷雨"), "124": ("100", "晴山沿い雪"),
    "125": ("112", "晴午後は雷雨"), "126": ("112", "晴昼頃から雨"), "127": ("112", "晴夕方から雨"),
    "128": ("112", "晴夜は雨"), "130": ("100", "朝の内霧後晴"), "131": ("100", "晴明け方霧"),
    "132": ("101", "晴朝夕曇"), "140": ("102", "晴時々雨で雷を伴う"), "160": ("104", "晴一時雪か雨"),
    "170": ("104", "晴時々雪か雨"), "181": ("115", "晴後雪か雨"),
    "200": ("200", "曇"), "201": ("201", "曇時々晴"), "202": ("202", "曇一時雨"),
    "203": ("202", "曇時々雨"), "204": ("204", "曇一時雪"), "205": ("204", "曇時々雪"),
    "206": ("202", "曇一時雨か雪"), "207": ("202", "曇時々雨か雪"), "208": ("202", "曇一時雨か雷雨"),
    "209": ("200", "霧"), "210": ("210", "曇後時々晴"), "211": ("210", "曇後晴"),
    "212": ("212", "曇後一時雨"), "213": ("212", "曇後時々雨"), "214": ("212", "曇後雨"),
    "215": ("215", "曇後一時雪"), "216": ("215", "曇後時々雪"), "217": ("215", "曇後雪"),
    "218": ("212", "曇後雨か雪"), "219": ("212", "曇後雨か雷雨"), "220": ("202", "曇朝夕一時雨"),
    "221": ("202", "曇朝の内一時雨"), "222": ("212", "曇夕方一時雨"), "223": ("201", "曇日中時々晴"),
    "224": ("212", "曇昼頃から雨"), "225": ("212", "曇夕方から雨"), "226": ("212", "曇夜は雨"),
    "228": ("215", "曇昼頃から雪"), "229": ("215", "曇夕方から雪"), "230": ("215", "曇夜は雪"),
    "231": ("200", "曇海上海岸は霧か霧雨"), "240": ("202", "曇時々雨で雷を伴う"),
    "250": ("204", "曇時々雪で雷を伴う"), "260": ("204", "曇一時雪か雨"), "270": ("204", "曇時々雪か雨"),
    "281": ("215", "曇後雪か雨"),
    "300": ("300", "雨"), "301": ("301", "雨時々晴"), "302": ("302", "雨時々止む"),
    "303": ("303", "雨時々雪"), "304": ("300", "雨か雪"), "306": ("300", "大雨"),
    "308": ("308", "雨で暴風を伴う"), "309": ("303", "雨一時雪"), "311": ("311", "雨後晴"),
    "313": ("313", "雨後曇"), "314": ("314", "雨後時々雪"), "315": ("314", "雨後雪"),
    "316": ("311", "雨か雪後晴"), "317": ("313", "雨か雪後曇"), "320": ("311", "朝の内雨後晴"),
    "321": ("313", "朝の内雨後曇"), "322": ("303", "雨朝晩一時雪"), "323": ("311", "雨昼頃から晴"),
    "324": ("311", "雨夕方から晴"), "325": ("311", "雨夜は晴"), "326": ("314", "雨夕方から雪"),
    "327": ("314", "雨夜は雪"), "328": ("300", "雨一時強く降る"), "329": ("300", "雨一時みぞれ"),
    "340": ("400", "雪か雨"), "350": ("300", "雨で雷を伴う"), "361": ("411", "雪か雨後晴"),
    "371": ("413", "雪か雨後曇"),
    "400": ("400", "雪"), "401": ("401", "雪時々晴"), "402": ("402", "雪時々止む"),
    "403": ("403", "雪時々雨"), "405": ("400", "大雪"), "406": ("406", "風雪強い"),
    "407": ("406", "暴風雪"), "409": ("403", "雪一時雨"), "411": ("411", "雪後晴"),
    "413": ("413", "雪後曇"), "414": ("414", "雪後雨"), "420": ("411", "朝の内雪後晴"),
    "421": ("413", "朝の内雪後曇"), "422": ("414", "雪昼頃から雨"), "423": ("414", "雪夕方から雨"),
    "425": ("400", "雪一時強く降る"), "426": ("400", "雪後みぞれ"), "427": ("400", "雪一時みぞれ"),
    "450": ("400", "雪で雷を伴う"),
}


def telop(code):
    """天気コードからアイコンと文字を返す。表にないコードは最初の1桁で大まかに決める"""
    if code in TELOPS:
        return TELOPS[code]
    head = str(code)[:1]
    return {"1": ("100", "晴"), "2": ("200", "曇"), "3": ("300", "雨"), "4": ("400", "雪")}.get(head, ("200", "不明"))


def get_areas():
    """地域リストを取得する"""
    return requests.get(AREA_URL, timeout=10).json()


def get_forecast(office_code):
    """地域コードの天気予報を取得し、日ごとのリストにして返す"""
    data = requests.get(FORECAST_URL.format(code=office_code), timeout=10).json()

    days = []
    # data[1] が週間予報（7日分）。ない地域もあるので、そのときは3日間の予報を使う
    if len(data) > 1:
        weekly = data[1]["timeSeries"]
        dates = weekly[0]["timeDefines"]
        codes = weekly[0]["areas"][0]["weatherCodes"]
        temps = weekly[1]["areas"][0] if len(weekly) > 1 else {}
        mins = temps.get("tempsMin", [""] * len(dates))
        maxs = temps.get("tempsMax", [""] * len(dates))
        for i, d in enumerate(dates):
            days.append({"date": d[:10], "code": codes[i], "min": mins[i], "max": maxs[i]})
    else:
        short = data[0]["timeSeries"][0]
        for d, c in zip(short["timeDefines"], short["areas"][0]["weatherCodes"]):
            days.append({"date": d[:10], "code": c, "min": "", "max": ""})

    area_name = data[0]["timeSeries"][0]["areas"][0]["area"]["name"]
    publisher = data[0]["publishingOffice"]
    report_time = data[0]["reportDatetime"]
    return area_name, publisher, report_time, days


def day_card(day):
    """1日分の天気カード"""
    icon, text = telop(day["code"])
    low = f'{day["min"]}°C' if day["min"] else "--"
    high = f'{day["max"]}°C' if day["max"] else "--"
    return ft.Container(
        col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
        bgcolor=ft.Colors.WHITE,
        border_radius=10,
        padding=12,
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=6,
            controls=[
                ft.Text(day["date"], weight=ft.FontWeight.BOLD),
                ft.Image(src=f"weather/{icon}.svg", width=72, height=48),
                ft.Text(text, size=13),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Text(low, color=ft.Colors.BLUE),
                        ft.Text("/"),
                        ft.Text(high, color=ft.Colors.RED),
                    ],
                ),
            ],
        ),
    )


def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.appbar = ft.AppBar(
        leading=ft.Icon(ft.Icons.WB_SUNNY),
        title=ft.Text("天気予報"),
        bgcolor=ft.Colors.DEEP_PURPLE_900,
        color=ft.Colors.WHITE,
    )

    title = ft.Text("左の一覧から地域を選んでください", size=18, weight=ft.FontWeight.BOLD)
    info = ft.Text("", size=12, color=ft.Colors.GREY_800)
    cards = ft.ResponsiveRow(spacing=10, run_spacing=10)
    loading = ft.ProgressRing(visible=False, width=24, height=24)

    def show_forecast(office_code, office_name):
        title.value = f"{office_name}（{office_code}）"
        info.value = ""
        cards.controls.clear()
        loading.visible = True
        page.update()
        try:
            area_name, publisher, report_time, days = get_forecast(office_code)
            info.value = f"{area_name}　{publisher}　{report_time[:16].replace('T', ' ')} 発表"
            cards.controls = [day_card(d) for d in days]
        except Exception as err:
            info.value = f"予報を取得できませんでした: {err}"
        loading.visible = False
        page.update()

    def make_click(code, name):
        return lambda e: show_forecast(code, name)

    # 地域リスト（地方 -> 都府県）を作る
    region_list = ft.ListView(expand=True)
    try:
        areas = get_areas()
        offices = areas["offices"]
        for center_code, center in areas["centers"].items():
            tiles = []
            for office_code in center["children"]:
                office = offices.get(office_code)
                if office is None:
                    continue
                tiles.append(
                    ft.ListTile(
                        title=ft.Text(office["name"]),
                        subtitle=ft.Text(office_code),
                        on_click=make_click(office_code, office["name"]),
                    )
                )
            region_list.controls.append(
                ft.ExpansionTile(
                    title=ft.Text(center["name"]),
                    subtitle=ft.Text(center_code),
                    controls=tiles,
                )
            )
    except Exception as err:
        region_list.controls.append(ft.Text(f"地域リストを取得できませんでした: {err}"))

    sidebar = ft.Container(
        width=260,
        bgcolor=ft.Colors.BLUE_GREY_100,
        content=ft.Column(
            controls=[
                ft.Container(padding=12, content=ft.Text("地域を選択", weight=ft.FontWeight.BOLD)),
                region_list,
            ]
        ),
    )

    main_area = ft.Container(
        expand=True,
        bgcolor=ft.Colors.BLUE_GREY_50,
        padding=16,
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            controls=[ft.Row([title, loading]), info, cards],
        ),
    )

    page.add(ft.Row(expand=True, spacing=0, controls=[sidebar, main_area]))


if __name__ == "__main__":
    ft.run(main, assets_dir="assets")
