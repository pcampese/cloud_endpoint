import io
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone
from PIL import Image, ImageDraw, ImageFont

# --- Configuration ---
LATITUDE = 42.4154
LONGITUDE = -71.1565
WIDTH = 800
HEIGHT = 600
LAYOUT_ID = "V8-EIGHT-FOOT"

# Margins: 48px left margin ensures clearance from any Kindle status bar
MARGIN_LEFT = 48
MARGIN_RIGHT = 32

WEATHER_MAP = {
    0: ("Clear Sky", "SUN"),
    1: ("Mainly Clear", "SUN_CLOUD"),
    2: ("Partly Cloudy", "SUN_CLOUD"),
    3: ("Overcast", "CLOUD"),
    45: ("Foggy", "FOG"),
    48: ("Depositing Rime Fog", "FOG"),
    51: ("Light Drizzle", "RAIN_LIGHT"),
    53: ("Moderate Drizzle", "RAIN_LIGHT"),
    55: ("Dense Drizzle", "RAIN"),
    61: ("Slight Rain", "RAIN_LIGHT"),
    63: ("Moderate Rain", "RAIN"),
    65: ("Heavy Rain", "RAIN_HEAVY"),
    71: ("Slight Snow", "SNOW"),
    73: ("Moderate Snow", "SNOW"),
    75: ("Heavy Snow", "SNOW"),
    77: ("Snow Grains", "SNOW"),
    80: ("Slight Showers", "RAIN_LIGHT"),
    81: ("Moderate Showers", "RAIN"),
    82: ("Violent Showers", "RAIN_HEAVY"),
    85: ("Snow Showers", "SNOW"),
    86: ("Heavy Snow Showers", "SNOW"),
    95: ("Thunderstorm", "STORM"),
    96: ("Thunderstorm w/ Hail", "STORM"),
    99: ("Severe Thunderstorm", "STORM"),
}


def fetch_weather_data():
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={LATITUDE}&longitude={LONGITUDE}&"
        f"current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,wind_direction_10m&"
        f"hourly=temperature_2m,apparent_temperature,precipitation_probability,weather_code&"
        f"daily=weather_code,temperature_2m_max,temperature_2m_min,apparent_temperature_max,apparent_temperature_min,sunrise,sunset,precipitation_probability_max,uv_index_max&"
        f"temperature_unit=fahrenheit&wind_speed_unit=mph&precipitation_unit=inch&"
        f"timezone=America%2FNew_York"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "KindleDashboard/8.0"})
    with urllib.request.urlopen(req, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def _resolve_font_path():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(base_dir, "fonts", "arialbd.ttf"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def load_fonts():
    font_path = _resolve_font_path()
    if font_path:
        return {
            "mega": ImageFont.truetype(font_path, 146),
            "huge": ImageFont.truetype(font_path, 36),
            "large_bold": ImageFont.truetype(font_path, 28),
            "med_bold": ImageFont.truetype(font_path, 24),
            "small_bold": ImageFont.truetype(font_path, 22),
        }
    default = ImageFont.load_default()
    return {
        "mega": default,
        "huge": default,
        "large_bold": default,
        "med_bold": default,
        "small_bold": default,
    }


def draw_weather_icon(draw, icon_type, x, y, size=80):
    scale = size / 64.0
    cx = x + size // 2
    cy = y + size // 2
    line_w = max(3, int(4 * scale))

    if icon_type == "SUN":
        r = int(17 * scale)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255, outline=0, width=line_w)
        for dx, dy in [
            (-int(26 * scale), 0),
            (int(26 * scale), 0),
            (0, -int(26 * scale)),
            (0, int(26 * scale)),
            (-int(18 * scale), -int(18 * scale)),
            (int(18 * scale), -int(18 * scale)),
            (-int(18 * scale), int(18 * scale)),
            (int(18 * scale), int(18 * scale)),
        ]:
            draw.line([cx + int(dx * 0.7), cy + int(dy * 0.7), cx + dx, cy + dy], fill=0, width=line_w)

    elif icon_type == "CLOUD":
        draw.ellipse([cx - int(17 * scale), cy - int(6 * scale), cx + int(2 * scale), cy + int(13 * scale)], fill=255, outline=0, width=line_w)
        draw.ellipse([cx - int(6 * scale), cy - int(14 * scale), cx + int(14 * scale), cy + int(6 * scale)], fill=255, outline=0, width=line_w)
        draw.ellipse([cx + int(4 * scale), cy - int(4 * scale), cx + int(21 * scale), cy + int(13 * scale)], fill=255, outline=0, width=line_w)
        draw.rectangle([cx - int(12 * scale), cy + int(3 * scale), cx + int(15 * scale), cy + int(13 * scale)], fill=255)
        draw.line([cx - int(15 * scale), cy + int(13 * scale), cx + int(17 * scale), cy + int(13 * scale)], fill=0, width=line_w)

    elif icon_type == "SUN_CLOUD":
        r = int(12 * scale)
        scx = cx - int(6 * scale)
        scy = cy - int(8 * scale)
        draw.ellipse([scx - r, scy - r, scx + r, scy + r], fill=255, outline=0, width=line_w)
        for dx, dy in [(-int(8 * scale), -int(13 * scale)), (0, -int(20 * scale)), (int(12 * scale), -int(20 * scale))]:
            draw.line([cx + int(dx * 0.7), cy + int(dy * 0.7), cx + dx, cy + dy], fill=0, width=line_w)
        draw.ellipse([cx - int(17 * scale), cy - int(6 * scale), cx + int(2 * scale), cy + int(13 * scale)], fill=255, outline=0, width=line_w)
        draw.ellipse([cx - int(6 * scale), cy - int(14 * scale), cx + int(14 * scale), cy + int(6 * scale)], fill=255, outline=0, width=line_w)
        draw.ellipse([cx + int(4 * scale), cy - int(4 * scale), cx + int(21 * scale), cy + int(13 * scale)], fill=255, outline=0, width=line_w)
        draw.rectangle([cx - int(12 * scale), cy + int(3 * scale), cx + int(15 * scale), cy + int(13 * scale)], fill=255)
        draw.line([cx - int(15 * scale), cy + int(13 * scale), cx + int(17 * scale), cy + int(13 * scale)], fill=0, width=line_w)

    elif "RAIN" in icon_type:
        draw.ellipse([cx - int(16 * scale), cy - int(11 * scale), cx + int(4 * scale), cy + int(9 * scale)], fill=255, outline=0, width=line_w)
        draw.ellipse([cx - int(5 * scale), cy - int(19 * scale), cx + int(15 * scale), cy + int(2 * scale)], fill=255, outline=0, width=line_w)
        draw.ellipse([cx + int(4 * scale), cy - int(9 * scale), cx + int(21 * scale), cy + int(9 * scale)], fill=255, outline=0, width=line_w)
        draw.rectangle([cx - int(11 * scale), cy - int(2 * scale), cx + int(16 * scale), cy + int(9 * scale)], fill=255)
        draw.line([cx - int(14 * scale), cy + int(9 * scale), cx + int(19 * scale), cy + int(9 * scale)], fill=0, width=line_w)
        draw.line([cx - int(9 * scale), cy + int(13 * scale), cx - int(13 * scale), cy + int(23 * scale)], fill=0, width=line_w)
        draw.line([cx - int(2 * scale), cy + int(12 * scale), cx - int(6 * scale), cy + int(23 * scale)], fill=0, width=line_w)
        draw.line([cx + int(6 * scale), cy + int(13 * scale), cx + int(2 * scale), cy + int(23 * scale)], fill=0, width=line_w)
        if "HEAVY" in icon_type:
            draw.line([cx + int(14 * scale), cy + int(13 * scale), cx + int(10 * scale), cy + int(23 * scale)], fill=0, width=line_w)

    elif icon_type == "SNOW":
        draw.ellipse([cx - int(16 * scale), cy - int(11 * scale), cx + int(4 * scale), cy + int(9 * scale)], fill=255, outline=0, width=line_w)
        draw.ellipse([cx - int(5 * scale), cy - int(19 * scale), cx + int(15 * scale), cy + int(2 * scale)], fill=255, outline=0, width=line_w)
        draw.ellipse([cx + int(4 * scale), cy - int(9 * scale), cx + int(21 * scale), cy + int(9 * scale)], fill=255, outline=0, width=line_w)
        draw.line([cx - int(14 * scale), cy + int(9 * scale), cx + int(19 * scale), cy + int(9 * scale)], fill=0, width=line_w)
        for sx, sy in [(cx - int(8 * scale), cy + int(16 * scale)), (cx, cy + int(18 * scale)), (cx + int(8 * scale), cy + int(16 * scale))]:
            draw.ellipse([sx - int(3 * scale), sy - int(3 * scale), sx + int(3 * scale), sy + int(3 * scale)], fill=0)

    elif icon_type == "STORM":
        draw.ellipse([cx - int(16 * scale), cy - int(11 * scale), cx + int(4 * scale), cy + int(9 * scale)], fill=255, outline=0, width=line_w)
        draw.ellipse([cx - int(5 * scale), cy - int(19 * scale), cx + int(15 * scale), cy + int(2 * scale)], fill=255, outline=0, width=line_w)
        draw.ellipse([cx + int(4 * scale), cy - int(9 * scale), cx + int(21 * scale), cy + int(9 * scale)], fill=255, outline=0, width=line_w)
        draw.line([cx - int(14 * scale), cy + int(9 * scale), cx + int(19 * scale), cy + int(9 * scale)], fill=0, width=line_w)
        pts = [
            (cx - 1, cy + int(10 * scale)),
            (cx - int(6 * scale), cy + int(18 * scale)),
            (cx + 1, cy + int(18 * scale)),
            (cx - int(2 * scale), cy + int(27 * scale)),
        ]
        draw.line(pts, fill=0, width=line_w)

    else:
        draw.line([cx - int(18 * scale), cy - int(4 * scale), cx + int(18 * scale), cy - int(4 * scale)], fill=0, width=line_w)
        draw.line([cx - int(12 * scale), cy + int(4 * scale), cx + int(12 * scale), cy + int(4 * scale)], fill=0, width=line_w)
        draw.line([cx - int(18 * scale), cy + int(12 * scale), cx + int(18 * scale), cy + int(12 * scale)], fill=0, width=line_w)


def render_dashboard_bytes(landscape=True, weather=None):
    """Render the V8-EIGHT-FOOT weather dashboard and return PNG bytes."""
    if weather is None:
        weather = fetch_weather_data()
    fonts = load_fonts()

    # Use Open-Meteo's UTC offset for Arlington, MA so cloud servers in UTC render local time
    utc_offset = weather.get("utc_offset_seconds", -18000)
    local_tz = timezone(timedelta(seconds=utc_offset))
    now = datetime.now(local_tz)

    img = Image.new("L", (WIDTH, HEIGHT), color=255)
    draw = ImageDraw.Draw(img)

    cur = weather["current"]
    daily = weather["daily"]
    hourly = weather["hourly"]

    cur_code = cur["weather_code"]
    desc, icon_type = WEATHER_MAP.get(cur_code, ("Fair", "SUN"))

    # 1. HEADER
    date_str = now.strftime("%a, %b %d").upper()
    time_str = now.strftime("%I:%M %p").lstrip("0")
    hdr_left = f"ARLINGTON  •  {date_str}"
    draw.text((MARGIN_LEFT, 10), hdr_left, font=fonts["med_bold"], fill=0)

    hdr_right = f"{time_str}  [{LAYOUT_ID}]"
    tb = fonts["med_bold"].getbbox(hdr_right)
    draw.text((WIDTH - (tb[2] - tb[0]) - MARGIN_RIGHT, 10), hdr_right, font=fonts["med_bold"], fill=0)
    draw.line([(MARGIN_LEFT, 44), (WIDTH - MARGIN_RIGHT, 44)], fill=0, width=3)

    # 2. HERO WEATHER
    draw_weather_icon(draw, icon_type, MARGIN_LEFT, 52, size=110)

    temp_val = round(cur["temperature_2m"])
    draw.text((MARGIN_LEFT + 125, 34), f"{temp_val}°", font=fonts["mega"], fill=0)

    draw.text((MARGIN_LEFT + 370, 52), desc.upper(), font=fonts["huge"], fill=0)
    high_today = round(daily["temperature_2m_max"][0])
    low_today = round(daily["temperature_2m_min"][0])
    draw.text((MARGIN_LEFT + 370, 98), f"H: {high_today}°   L: {low_today}°", font=fonts["large_bold"], fill=0)

    feels_like = round(cur["apparent_temperature"])
    wind_spd = cur["wind_speed_10m"]
    draw.text((MARGIN_LEFT + 370, 140), f"Feels: {feels_like}°  •  Wind: {wind_spd:.0f} mph", font=fonts["med_bold"], fill=0)
    draw.line([(MARGIN_LEFT, 216), (WIDTH - MARGIN_RIGHT, 216)], fill=0, width=3)

    # 3. 4-CHECKPOINT HOURLY GRAPH
    draw.text((MARGIN_LEFT, 222), "HOURLY TREND (NEXT 8 HOURS)", font=fonts["large_bold"], fill=0)

    g_x1 = MARGIN_LEFT
    g_x2 = WIDTH - MARGIN_RIGHT
    g_y1 = 260
    g_y2 = 404
    draw.rounded_rectangle([g_x1, g_y1, g_x2, g_y2], radius=10, outline=0, width=3)

    cur_hour_iso = now.strftime("%Y-%m-%dT%H:00")
    start_idx = hourly["time"].index(cur_hour_iso) if cur_hour_iso in hourly["time"] else 0

    checkpoints = [0, 2, 5, 8]
    h_temps, h_feels, h_rains, h_labels = [], [], [], []

    for i, offset in enumerate(checkpoints):
        idx = start_idx + offset
        if idx < len(hourly["time"]):
            h_temps.append(round(hourly["temperature_2m"][idx]))
            h_feels.append(round(hourly["apparent_temperature"][idx]))
            h_rains.append(hourly["precipitation_probability"][idx])
            t = datetime.fromisoformat(hourly["time"][idx])
            h_labels.append("NOW" if i == 0 else t.strftime("%I %p").lstrip("0"))
        else:
            h_temps.append(temp_val)
            h_feels.append(feels_like)
            h_rains.append(0)
            h_labels.append("--")

    t_min = min(h_temps + h_feels) - 4
    t_max = max(h_temps + h_feels) + 4
    if t_max == t_min:
        t_max += 1

    num_pts = len(checkpoints)
    plot_x1, plot_x2 = g_x1 + 38, g_x2 - 38
    plot_y1, plot_y2 = g_y1 + 42, g_y2 - 58

    coords = []
    for i in range(num_pts):
        cx = plot_x1 + (i * (plot_x2 - plot_x1) // (num_pts - 1))
        norm_t = (h_temps[i] - t_min) / (t_max - t_min)
        cy = int(plot_y2 - (norm_t * (plot_y2 - plot_y1)))
        coords.append((cx, cy))

    for i in range(num_pts - 1):
        draw.line([coords[i], coords[i + 1]], fill=0, width=7)

    for i in range(num_pts):
        cx, cy = coords[i]
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=0)

        t_str = f"{h_temps[i]}°"
        tb = fonts["large_bold"].getbbox(t_str)
        draw.text((cx - (tb[2] - tb[0]) // 2, cy - 36), t_str, font=fonts["large_bold"], fill=0)

        fl_str = f"fl {h_feels[i]}°"
        fb = fonts["small_bold"].getbbox(fl_str)
        draw.text((cx - (fb[2] - fb[0]) // 2, cy + 14), fl_str, font=fonts["small_bold"], fill=0)

        r_val = h_rains[i]
        if r_val >= 20:
            r_str = f"{r_val}%"
            rb = fonts["med_bold"].getbbox(r_str)
            rw = rb[2] - rb[0]
            draw.rectangle([cx - rw // 2 - 6, g_y2 - 50, cx + rw // 2 + 6, g_y2 - 26], fill=0)
            draw.text((cx - rw // 2, g_y2 - 48), r_str, font=fonts["med_bold"], fill=255)

        lbl = h_labels[i]
        lb = fonts["med_bold"].getbbox(lbl)
        draw.text((cx - (lb[2] - lb[0]) // 2, g_y2 - 24), lbl, font=fonts["med_bold"], fill=0)

    # 4. 3-DAY OUTLOOK
    draw.text((MARGIN_LEFT, 414), "3-DAY OUTLOOK", font=fonts["large_bold"], fill=0)

    tile_y1, tile_y2 = 446, 588
    avail_w = WIDTH - MARGIN_LEFT - MARGIN_RIGHT
    col_gap = 14
    col_w = (avail_w - (2 * col_gap)) // 3

    for d in range(1, 4):
        col_x = MARGIN_LEFT + ((d - 1) * (col_w + col_gap))
        draw.rounded_rectangle([col_x, tile_y1, col_x + col_w, tile_y2], radius=10, outline=0, width=3)

        d_date = datetime.fromisoformat(daily["time"][d])
        day_name = d_date.strftime("%a %m/%d").upper()
        d_code = daily["weather_code"][d]
        _, d_icon = WEATHER_MAP.get(d_code, ("Fair", "SUN"))
        d_max = round(daily["temperature_2m_max"][d])
        d_min = round(daily["temperature_2m_min"][d])
        d_fl_max = round(daily["apparent_temperature_max"][d])
        d_fl_min = round(daily["apparent_temperature_min"][d])
        d_precip = daily["precipitation_probability_max"][d]

        db = fonts["med_bold"].getbbox(day_name)
        draw.text((col_x + (col_w - (db[2] - db[0])) // 2, tile_y1 + 8), day_name, font=fonts["med_bold"], fill=0)

        draw_weather_icon(draw, d_icon, col_x + 12, tile_y1 + 44, size=46)
        draw.text((col_x + 66, tile_y1 + 38), f"{d_max}°/{d_min}°", font=fonts["large_bold"], fill=0)
        draw.text((col_x + 66, tile_y1 + 70), f"Feels: {d_fl_max}°/{d_fl_min}°", font=fonts["small_bold"], fill=0)
        draw.text((col_x + 66, tile_y1 + 96), f"{d_precip}% Rain", font=fonts["small_bold"], fill=0)

    out_img = img.transpose(Image.Transpose.ROTATE_270) if landscape else img
    buf = io.BytesIO()
    out_img.save(buf, format="PNG")
    return buf.getvalue()
