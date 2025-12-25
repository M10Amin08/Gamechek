import telebot
import requests
from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from datetime import date
from config import *
from DML import *
from DQL import *
import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
                    handlers=[logging.FileHandler("bot.log", encoding="utf-8"),
                              logging.StreamHandler()])
logger = logging.getLogger("main")


def escape(text):
    if not text:
        return ""
    for c in r"_*[]()~`>#+-=|{}.!":
        text = text.replace(c, f"\\{c}")
    return text


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}
today = date.today().strftime("%Y-%m-%d")
print(today)
new_pages = {}
pop_pages = {}
top_pages = {}
bot = telebot.TeleBot(bot_token)
params = {
    "key": api_key,
    "page": 1,
    "page_size": 10,
    "oldest_date": "1958-10-18",
    "ordering": "-released"
}
buttons = {"hint": "💡 راهنما",
           "mygame": "🌟 بازی های من".strip(),
           "games": "🎮 لیست بازی ها",
           "search": "🔎 جستجو",
           "played": "✅ تمام شده",
           "playing": "⏳ در حال بازی کردن",
           "Back": "🏡 بازگشت به منوی اصلی",
           "top": "🔥 برترین‌ها",
           "popu": "🌟 معروف‌ترین‌ها",
           "new": "🆕 جدیدترین‌ها"
           }

search_param = {"page": 1}
user_steps = {}
search_text = {}
Support = support_cid
Help_M = {
    buttons["games"]: "بخش اصلی بات برای دسترسی به تمام بازی ها",
    buttons["search"]: "جستجوی بازی مورد نظر",
    buttons["mygame"]: "مشاهده بازی هایی که آن را به اتمام رسانده اید یا درحال بازی کردن آن هستید",
    buttons["hint"]: "مشاهده این منو😅",
    buttons["new"]: "مشاهده جدیدترین بازی های منتشر شده تا به امروز",
    buttons["popu"]: "مشاهده محبوب ترین بازی های منتشر شده تا به امروز",
    buttons["top"]: "مشاهده بازی هایی با بالاترین متاکریتیک",
    "ارتباط باادمین": "پیام به صاحب و سازنده بات"
}
url = f"https://api.rawg.io/api/games?key={params['key']}&page_size={params['page_size']}&ordering={params['ordering']}"


def send_search_page(cid, page):
    query = search_text[cid]
    search_param[cid]["page"] = page
    search_url = (
        f"https://api.rawg.io/api/games"
        f"?key={params['key']}"
        f"&search={query}"
        f"&search_exact=true"
        f"&search_precise=true"
        f"&ordering=-released"
        f"&page={page}"
        f"&page_size=10"
    )
    res = requests.get(search_url, headers=HEADERS).json()
    results = res.get("results", [])
    kb = InlineKeyboardMarkup()
    if results:
        for g in results:
            gid = str(g["id"])
            kb.add(
                InlineKeyboardButton(
                    text=f"{g['name']} | {g.get('released', '')}",
                    callback_data=gid
                )
            )
    buttons = []
    if page > 1:
        buttons.append(InlineKeyboardButton(
            "◀️ قبلی", callback_data="P_page_S"))
    if len(results) == 10:
        buttons.append(InlineKeyboardButton(
            "بعدی ▶️", callback_data="N_page_S"))
    if buttons:
        kb.add(*buttons)
    bot.send_message(
        cid,
        f"🔎 نتیجه برای *{escape(query)}*\nصفحه {page}",
        reply_markup=kb,
        parse_mode="MarkdownV2"
    )


@bot.message_handler(commands=["start"])
def start_M(message):
    cid = message.chat.id
    raw_username = message.chat.username
    username = escape(raw_username) if raw_username else f"user_{cid}"
    insert_table_users(cid, username)
    if user_exist(cid):
        update_user(username, cid)
    keyB_main = ReplyKeyboardMarkup(resize_keyboard=True)
    keyB_main.add(buttons["games"])
    keyB_main.add(buttons["mygame"], buttons["search"])
    keyB_main.add(buttons["hint"])
    logger.info(f"USER_START | cid={cid} | username={username}")
    text = "*ghooty*"
    bot.send_message(
        chat_id=cid, text=f"سلام  {username}👋\n به ربات {text} خوش آمدید ", reply_markup=keyB_main, parse_mode="MarkdownV2")


@bot.callback_query_handler(func=lambda call: call.data.isdigit())
def game_detail_handler(call):
    cid = call.message.chat.id
    mid = call.message.message_id
    game_id = call.data
    bot.delete_message(cid, mid)
    send_game_detail(cid, game_id)


@bot.message_handler(func=lambda message: message.text == buttons["hint"])
def hint_menu(message):
    cid = message.chat.id
    text1 = "💡منوی راهنما \n"
    for i, y in Help_M.items():
        text1 += f"{i} :\n{y}\n\n"
    bot.send_message(chat_id=cid,
                     text=f"{text1} [ارتباط با ادمین](tg://user?id={str(Support)})", parse_mode="MarkdownV2")


@bot.message_handler(func=lambda message: message.text == buttons["Back"])
def hint_menu(message):
    cid = message.chat.id
    keyB_main = ReplyKeyboardMarkup(resize_keyboard=True)
    keyB_main.add(buttons["games"])
    keyB_main.add(buttons["mygame"], buttons["search"])
    keyB_main.add(buttons["hint"])
    bot.send_message(chat_id=cid,
                     text="🔵 صفحه اصلی ربات:", reply_markup=keyB_main, parse_mode="MarkdownV2")


@bot.message_handler(func=lambda message: message.text == buttons["search"])
def search_menu(message):
    cid = message.chat.id
    user_steps[cid] = 'SeA'
    bot.send_message(chat_id=cid, text='نام بازی مورد نظر را بنویسید:',
                     parse_mode="MarkdownV2")


@bot.message_handler(func=lambda message: message.text == buttons['mygame'])
def mygames_handler(message):
    cid = message.chat.id
    myg_button = ReplyKeyboardMarkup(resize_keyboard=True)
    myg_button.add(buttons['playing'])
    myg_button.add(buttons['played'])
    myg_button.add(buttons['Back'])
    bot.send_message(
        chat_id=cid, text=buttons['mygame'], reply_markup=myg_button)


@bot.message_handler(func=lambda message: message.text == buttons['games'])
def games_handler(message):
    cid = message.chat.id
    myg_button = ReplyKeyboardMarkup(resize_keyboard=True)
    myg_button.add(buttons["new"])
    myg_button.add(buttons['popu'], buttons["top"])
    myg_button.add(buttons['Back'])
    bot.send_message(
        chat_id=cid, text=buttons['games'], reply_markup=myg_button)


@bot.message_handler(func=lambda message: message.text == buttons['new'])
def new_handler(message):
    cid = message.chat.id
    send_new_page(cid, 1)


@bot.message_handler(func=lambda message: message.text == buttons['popu'])
def popular_handler(message):
    cid = message.chat.id
    send_pop_page(cid, 1)


@bot.message_handler(func=lambda message: message.text == buttons['top'])
def popular_handler(message):
    cid = message.chat.id
    send_top_page(cid, 1)


@bot.callback_query_handler(func=lambda call: call.data in ["N_page_S", "P_page_S"])
def paging_handler(call):
    cid = call.message.chat.id
    mid = call.message.message_id
    page = search_param[cid]["page"]
    if call.data == "N_page_S":
        page += 1
    else:
        page -= 1
        if page < 1:
            page = 1
    bot.delete_message(cid, mid)
    send_search_page(cid, page)


@bot.callback_query_handler(func=lambda call: call.data in ["N_next", "N_prev"])
def new_paging_handler(call):
    cid = call.message.chat.id
    mid = call.message.message_id
    page = new_pages.get(cid, 1)
    if call.data == "N_next":
        page += 1
    else:
        page -= 1
        if page < 1:
            page = 1
    bot.delete_message(cid, mid)
    send_new_page(cid, page)


@bot.callback_query_handler(func=lambda call: call.data in ["P_next", "P_prev"])
def pop_paging_handler(call):
    cid = call.message.chat.id
    mid = call.message.message_id
    page = pop_pages.get(cid, 1)
    if call.data == "P_next":
        page += 1
    else:
        page -= 1
        if page < 1:
            page = 1
    bot.delete_message(cid, mid)
    send_pop_page(cid, page)


@bot.callback_query_handler(func=lambda call: call.data.startswith("TRAILER_"))
def trailer_handler(call):
    cid = call.message.chat.id
    game_id = call.data.split("_")[1]
    url = f"https://api.rawg.io/api/games/{game_id}/movies?key={params['key']}"
    res = requests.get(url, headers=HEADERS).json()
    results = res.get("results", [])
    if not results:
        game_url = f"https://api.rawg.io/api/games/{game_id}?key={params['key']}"
        game_res = requests.get(game_url).json()
        name = game_res.get("name", "game")
        yt = name.replace(" ", "+")
        logger.warning(f"TRAILER_NOT_FOUND | cid={cid} | game_id={game_id}")
        bot.send_message(
            cid,
            f"🎬 تریلر رسمی:\nhttps://www.youtube.com/results?search_query={yt}+trailer"
        )
        return
    movie = results[0]
    data = movie.get("data", {})
    video_url = data.get("480") or data.get("max")
    if not video_url:
        bot.answer_callback_query(
            call.id,
            "❌ لینک ویدیو معتبر نیست",
            show_alert=True
        )
        return
    bot.send_video(
        chat_id=cid,
        video=video_url,
        caption="🎬 تریلر بازی",
        supports_streaming=True
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith(("PLAYING_", "PLAYED_")))
def update_user_game_status(call):
    cid = call.message.chat.id
    game_id = int(call.data.split("_")[1])
    status = "playing" if call.data.startswith("PLAYING_") else "finished"
    if user_games_exist(cid, game_id):
        update_user_games(status, cid, game_id)
        msg = f"✅ وضعیت بازی بروزرسانی شد: {status}"
        logger.info(
            f"GAME_STATUS_UPDATE | cid={cid} | game_id={game_id} | status={status}")
    else:
        insert_table_user_games(cid, game_id, status)
        msg = f"✅ بازی به لیست شما اضافه شد : {status}"
    bot.answer_callback_query(call.id, msg)


def get_game_name(game_id):
    url = f"https://api.rawg.io/api/games/{game_id}?key={params['key']}"
    res = requests.get(url).json()
    return res.get("name", "نامشخص")


@bot.message_handler(func=lambda message: message.text in [buttons['playing'], buttons['played']])
def show_user_games(message):
    cid = message.chat.id
    status = "playing" if message.text == buttons['playing'] else "finished"
    games = get_user_games_by_status(cid, status)
    if not games:
        bot.send_message(cid, "❌ هنوز بازی‌ای تو این لیست نداری")
        return
    kb = InlineKeyboardMarkup()
    for g in games:
        gid = g["game_id"]
        name = escape(get_game_name(gid))
        kb.add(InlineKeyboardButton(name, callback_data=str(gid)))
    bot.send_message(
        cid,
        f"🎮 بازی‌های شما ({message.text}):",
        reply_markup=kb
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("RATE_"))
def rate_game_handler(call):
    cid = call.message.chat.id
    game_id = call.data.split("_")[1]
    kb = InlineKeyboardMarkup(row_width=5)
    for i in range(1, 6):
        kb.add(
            InlineKeyboardButton(
                f"{i} ⭐",
                callback_data=f"RATESET_{game_id}_{i}"
            )
        )
    bot.send_message(
        cid,
        "⭐ امتیاز خودت رو انتخاب کن:",
        reply_markup=kb
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("RATESET_"))
def save_rating_handler(call):
    cid = call.message.chat.id
    _, game_id, rating = call.data.split("_")
    game_id = int(game_id)
    rating = int(rating)
    if rating_exist(cid, game_id):
        update_table_ratings(rating, cid, game_id)
        msg = "✅ امتیاز شما بروزرسانی شد"
    else:
        insert_table_ratings(cid, game_id, rating)
        msg = "✅ امتیاز شما ثبت شد"
    bot.answer_callback_query(call.id, "⭐ ثبت شد")
    logger.info(
        f"GAME_RATING | cid={cid} | game_id={game_id} | rating={rating}")
    bot.delete_message(cid, call.message.message_id)
    bot.send_message(cid, msg)


@bot.callback_query_handler(func=lambda call: call.data in ["T_next", "T_prev"])
def pop_paging_handler(call):
    cid = call.message.chat.id
    mid = call.message.message_id
    page = top_pages.get(cid, 1)
    if call.data == "T_next":
        page += 1
    else:
        page -= 1
        if page < 1:
            page = 1
    bot.delete_message(cid, mid)
    send_top_page(cid, page)


@bot.callback_query_handler(func=lambda call: call.data == "DEBUG")
def debug_handler(call):
    pass


@bot.message_handler(func=lambda message: user_steps.get(message.chat.id) == 'SeA')
def step_A_handler(message):
    cid = message.chat.id
    query = message.text.strip()
    search_text[cid] = query
    search_param[cid] = {"page": 1}
    logger.info(f"USER_SEARCH | cid={cid} | query={query}")
    send_search_page(cid, 1)


def send_new_page(cid, page):
    new_pages[cid] = page
    today = date.today().strftime("%Y-%m-%d")
    dates_range = f"{params['oldest_date']},{today}"
    new_url = (
        f"https://api.rawg.io/api/games"
        f"?key={params['key']}"
        f"&dates={dates_range}"
        f"&ordering=-released"
        f"&page={page}"
        f"&page_size=10"
    )
    res = requests.get(new_url).json()
    results = res.get("results", [])
    kb = InlineKeyboardMarkup()
    for g in results:
        gid = str(g["id"])
        kb.add(InlineKeyboardButton(
            text=f"{g['name']} | {g.get('released', '')}",
            callback_data=gid
        ))
    nav = []
    if page > 1:
        nav.append(InlineKeyboardButton("◀️ قبلی", callback_data="N_prev"))
    if len(results) == 10:
        nav.append(InlineKeyboardButton("بعدی ▶️", callback_data="N_next"))
    if nav:
        kb.add(*nav)
    bot.send_message(
        cid,
        f"🆕 *جدیدترین بازی‌ها*\nصفحه {page}",
        reply_markup=kb,
        parse_mode="MarkdownV2"
    )


def send_pop_page(cid, page):
    pop_pages[cid] = page
    new_url = (
        f"https://api.rawg.io/api/games"
        f"?key={params['key']}"
        f"&ordering=-added"
        f"&page={page}"
        f"&page_size=10"
    )
    res = requests.get(new_url).json()
    results = res.get("results", [])
    kb = InlineKeyboardMarkup()
    for g in results:
        gid = str(g["id"])
        kb.add(InlineKeyboardButton(
            text=f"{g['name']} | {g.get('released', '')}",
            callback_data=gid
        ))
    nav = []
    if page > 1:
        nav.append(InlineKeyboardButton("◀️ قبلی", callback_data="P_prev"))
    if len(results) == 10:
        nav.append(InlineKeyboardButton("بعدی ▶️", callback_data="P_next"))
    if nav:
        kb.add(*nav)
    bot.send_message(
        cid,
        f"🌟 *محبوب ترین بازی‌ها*\nصفحه {page}",
        reply_markup=kb,
        parse_mode="MarkdownV2"
    )


def send_top_page(cid, page):
    top_pages[cid] = page
    new_url = (
        f"https://api.rawg.io/api/games"
        f"?key={params['key']}"
        f"&ordering=-metacritic"
        f"&page={page}"
        f"&page_size=10"
    )
    res = requests.get(new_url).json()
    results = res.get("results", [])
    kb = InlineKeyboardMarkup()
    for g in results:
        gid = str(g["id"])
        kb.add(InlineKeyboardButton(
            text=f"{g['name']} | {g.get('released', '')}",
            callback_data=gid
        ))
    nav = []
    if page > 1:
        nav.append(InlineKeyboardButton("◀️ قبلی", callback_data="T_prev"))
    if len(results) == 10:
        nav.append(InlineKeyboardButton("بعدی ▶️", callback_data="T_next"))
    if nav:
        kb.add(*nav)
    bot.send_message(
        cid,
        f"🔝 *برترین بازی‌ها*\nصفحه {page}",
        reply_markup=kb,
        parse_mode="MarkdownV2"
    )


def send_game_detail(cid, game_id):
    url = f"https://api.rawg.io/api/games/{game_id}?key={params['key']}"
    res = requests.get(url).json()
    name = res.get("name", "نامشخص")
    released = escape(str(res.get("released", "—")))
    metacritic = escape(str(res.get("metacritic", "—")))
    genres = escape(", ".join([g["name"]
                    for g in res.get("genres", [])])) or "—"
    platforms = escape(", ".join(
        [p["platform"]["name"] for p in res.get("platforms", [])]
    )) or "—"
    user_rating = get_user_rating(cid, game_id)
    avg_rating = get_game_avg_rating(game_id)
    user_rating_text = (
        escape(f"{user_rating} ⭐") if user_rating else "ثبت نشده"
    )
    avg_rating_text = (
        escape(f"{avg_rating} ⭐") if avg_rating else "—"
    )
    text = (
        f"🎮 *{escape(name)}*\n\n"
        f"📅 انتشار: {released}\n"
        f"⭐ امتیاز شما: {user_rating_text}\n"
        f"⭐ امتیاز کاربران: {avg_rating_text}\n"
        f"🏆 متاکریتیک: {metacritic}\n\n"
        f"🏷 ژانرها:\n{genres}\n\n"
        f"🖥 پلتفرم‌ها:\n{platforms}\n\n"
    )
    kb = InlineKeyboardMarkup()
    kb.add(
        InlineKeyboardButton(
            "⏳ در حال بازی", callback_data=f"PLAYING_{game_id}"),
        InlineKeyboardButton("✅ تمام شده", callback_data=f"PLAYED_{game_id}")
    )
    kb.add(
        InlineKeyboardButton("💯 ثبت امتیاز", callback_data=f"RATE_{game_id}")
    )
    kb.add(
        InlineKeyboardButton(
            "🎬 نمایش تریلر", callback_data=f"TRAILER_{game_id}")
    )
    img = res.get("background_image")
    logger.info(f"GAME_VIEW | cid={cid} | game_id={game_id}")
    if img:
        bot.send_photo(cid, img, caption=text,
                       parse_mode="MarkdownV2", reply_markup=kb)
    else:
        bot.send_message(cid, text, parse_mode="MarkdownV2", reply_markup=kb)


bot.infinity_polling()
