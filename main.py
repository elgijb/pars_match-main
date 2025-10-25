import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from tournament_simulator import run_tournament_analysis


def create_driver():
    options = webdriver.ChromeOptions()
    options.add_argument('--start-maximized')
    options.add_argument('--disable-blink-features=AutomationControlled')
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver


def accept_cookies_if_present(driver):
    try:
        btn = WebDriverWait(driver, 3).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 'button#onetrust-accept-btn-handler, button[id*="accept"], button[class*="accept"]'))
        )
        btn.click()
    except:
        pass


def switch_sport(driver, sport_name):
    sports_buttons = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, '[class*="tabs"] a, [class*="sport"] a'))
    )
    for btn in sports_buttons:
        try:
            if sport_name.lower() in btn.text.strip().lower():
                btn.click()
                time.sleep(1)
                break
        except:
            continue


def get_match_elements(driver):
    matches = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, '[id^="g_"], [id^="m_"]'))
    )
    return matches


def open_match_details(driver, match_element):
    driver.execute_script("arguments[0].scrollIntoView(true);", match_element)
    match_element.click()
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, '[class*="detail"], [class*="match"]'))
    )


def get_basic_info(driver):
    league = ""
    teams = []
    status = ""
    score = ["", ""]
    date_text = ""

    try:
        league_el = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, '[class*="tournamentHeader"], [class*="tournamentHeader__country"]'))
        )
        league = league_el.text.strip()
    except:
        league = ""

    try:
        team_els = driver.find_elements(By.CSS_SELECTOR, '[class*="participant__participantName"], [class*="participant--home"] [class*="name"], [class*="participant--away"] [class*="name"]')
        for t in team_els:
            txt = t.text.strip()
            if txt:
                teams.append(txt)
    except:
        teams = []

    try:
        status_el = driver.find_element(By.CSS_SELECTOR, '[class*="status"], [class*="subHeader"]')
        status = status_el.text.strip()
    except:
        status = ""

    try:
        score_els = driver.find_elements(By.CSS_SELECTOR, '[class*="scoreboard"] span, [class*="detailScore__wrapper"] span')
        scores_clean = [s.text.strip() for s in score_els if s.text.strip().isdigit()]
        if len(scores_clean) >= 2:
            score = [scores_clean[0], scores_clean[1]]
    except:
        score = ["", ""]

    try:
        date_el = driver.find_element(By.CSS_SELECTOR, '[class*="startTime"], [class*="startTime"] span, [class*="info"] [class*="start"]')
        date_text = date_el.text.strip()
    except:
        date_text = ""

    home_team = teams[0] if len(teams) > 0 else ""
    away_team = teams[1] if len(teams) > 1 else ""

    return {
        "league": league,
        "team_home": home_team,
        "team_away": away_team,
        "date": date_text,
        "status": status,
        "score_home": score[0],
        "score_away": score[1],
    }


def open_stats_tab(driver):
    tabs = driver.find_elements(By.CSS_SELECTOR, 'a, div')
    for tab in tabs:
        try:
            text_val = tab.text.strip().lower()
            if "статист" in text_val or "stats" in text_val or "statistics" in text_val:
                driver.execute_script("arguments[0].scrollIntoView(true);", tab)
                tab.click()
                time.sleep(0.5)
                break
        except:
            continue


def get_stats(driver):
    stats_data = {}
    stat_rows = driver.find_elements(By.CSS_SELECTOR, '[class*="statistics"] [class*="row"], [class*="detailStats"] [class*="row"]')
    for row in stat_rows:
        try:
            cells = row.find_elements(By.CSS_SELECTOR, 'div')
            if len(cells) >= 3:
                left_val = cells[0].text.strip()
                metric = cells[1].text.strip()
                right_val = cells[2].text.strip()
                if metric:
                    stats_data[metric + "_home"] = left_val
                    stats_data[metric + "_away"] = right_val
        except:
            continue
    return stats_data


def go_back(driver):
    driver.back()
    WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, '[id^="g_"], [id^="m_"]'))
    )


def parse_day(sport="Хоккей", base_url="https://www.flashscore.com.ua/"):
    driver = create_driver()
    driver.get(base_url)
    accept_cookies_if_present(driver)
    switch_sport(driver, sport)
    time.sleep(2)

    matches = get_match_elements(driver)
    results = []

    for idx, match in enumerate(matches):
        try:
            open_match_details(driver, match)
        except:
            continue

        basic = get_basic_info(driver)

        try:
            open_stats_tab(driver)
            stats = get_stats(driver)
        except:
            stats = {}

        full_record = {**basic, **stats}
        results.append(full_record)
        go_back(driver)
        time.sleep(0.5)

    driver.quit()

    df = pd.DataFrame(results)
    df.to_excel("full_day_matches.xlsx", index=False)

    return df


def main():
    df = parse_day(sport="Хоккей", base_url="https://www.flashscore.com.ua/")
    print("Сохранено матчей:", len(df))
    print(df.head())

    print()
    run_tournament_analysis()


if __name__ == "__main__":
    main()
