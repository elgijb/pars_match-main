import random
import pandas as pd


group_d = {
    "Франция": 0.92,
    "Дания": 0.85,
    "Австралия": 0.70,
    "Тунис": 0.65
}

group_e = {
    "Германия": 0.85,
    "Япония": 0.65,
    "Испания": 0.85,
    "Коста-Рика": 0.55
}


def simulate_group(group):
    teams = list(group.keys())
    matches = [(teams[i], teams[j]) for i in range(len(teams)) for j in range(i + 1, len(teams))]
    table = {team: 0 for team in teams}
    for team1, team2 in matches:
        prob_team1_win = group[team1] / (group[team1] + group[team2])
        if random.random() < prob_team1_win:
            table[team1] += 3
        else:
            table[team2] += 3
    sorted_table = sorted(table.items(), key=lambda x: x[1], reverse=True)
    return sorted_table


def play_match(team1, team2, strength_map):
    s1 = strength_map[team1]
    s2 = strength_map[team2]
    prob_team1_win = s1 / (s1 + s2)
    if random.random() < prob_team1_win:
        return team1, team2
    else:
        return team2, team1


def simulate_tournament(group_d_data, group_e_data):
    all_strength = {**group_d_data, **group_e_data}
    sorted_d = simulate_group(group_d_data)
    sorted_e = simulate_group(group_e_data)

    semi1_pair = (sorted_d[0][0], sorted_e[1][0])
    semi2_pair = (sorted_e[0][0], sorted_d[1][0])

    semi1_winner, semi1_loser = play_match(semi1_pair[0], semi1_pair[1], all_strength)
    semi2_winner, semi2_loser = play_match(semi2_pair[0], semi2_pair[1], all_strength)

    champion, runner_up = play_match(semi1_winner, semi2_winner, all_strength)
    third_place, fourth_place = play_match(semi1_loser, semi2_loser, all_strength)

    finalists = [semi1_winner, semi2_winner]
    podium = [champion, runner_up, third_place]

    return {
        "group_d_table": sorted_d,
        "group_e_table": sorted_e,
        "semi1": semi1_pair,
        "semi2": semi2_pair,
        "finalists": finalists,
        "third_place_match": [semi1_loser, semi2_loser],
        "champion": champion,
        "runner_up": runner_up,
        "third_place": third_place,
        "fourth_place": fourth_place,
        "podium": podium
    }


def analyze_tournament(group_d_data, group_e_data, N=2000):
    all_teams = list(group_d_data.keys()) + list(group_e_data.keys())

    champion_count = {team: 0 for team in all_teams}
    finalist_count = {team: 0 for team in all_teams}
    podium_count = {team: 0 for team in all_teams}

    for _ in range(N):
        result = simulate_tournament(group_d_data, group_e_data)

        champion = result["champion"]
        finalists = result["finalists"]
        podium = result["podium"]

        champion_count[champion] += 1

        for t in finalists:
            finalist_count[t] += 1

        for t in podium:
            podium_count[t] += 1

    champion_prob = {team: champion_count[team] / N * 100 for team in all_teams}
    finalist_prob = {team: finalist_count[team] / N * 100 for team in all_teams}
    podium_prob = {team: podium_count[team] / N * 100 for team in all_teams}

    return champion_prob, finalist_prob, podium_prob


def run_tournament_analysis():
    one_run = simulate_tournament(group_d, group_e)

    print("Итоги группы D:")
    for place_idx, (team, pts) in enumerate(one_run["group_d_table"], start=1):
        print(f"{place_idx}. {team}: {pts} очков")

    print()
    print("Итоги группы E:")
    for place_idx, (team, pts) in enumerate(one_run["group_e_table"], start=1):
        print(f"{place_idx}. {team}: {pts} очков")

    print()
    print("Полуфиналы:")
    print(f"{one_run['semi1'][0]} vs {one_run['semi1'][1]}")
    print(f"{one_run['semi2'][0]} vs {one_run['semi2'][1]}")

    print()
    print("Финалисты:")
    print(f"{one_run['finalists'][0]} и {one_run['finalists'][1]}")

    print()
    print("Матч за 3 место:")
    print(f"{one_run['third_place_match'][0]} vs {one_run['third_place_match'][1]}")

    print()
    print("Итог турнира (одна симуляция):")
    print("1 место:", one_run["champion"])
    print("2 место:", one_run["runner_up"])
    print("3 место:", one_run["third_place"])
    print("4 место:", one_run["fourth_place"])

    champion_prob, finalist_prob, podium_prob = analyze_tournament(group_d, group_e, N=2000)

    champion_df = pd.DataFrame([
        {"team": team, "champion_probability": champion_prob[team]}
        for team in champion_prob
    ]).sort_values(by="champion_probability", ascending=False)

    finalist_df = pd.DataFrame([
        {"team": team, "final_probability": finalist_prob[team]}
        for team in finalist_prob
    ]).sort_values(by="final_probability", ascending=False)

    podium_df = pd.DataFrame([
        {"team": team, "podium_probability": podium_prob[team]}
        for team in podium_prob
    ]).sort_values(by="podium_probability", ascending=False)

    print()
    print("Вероятность стать чемпионом (%)")
    print(champion_df.to_string(index=False))

    print()
    print("Вероятность выйти в финал (%)")
    print(finalist_df.to_string(index=False))

    print()
    print("Вероятность попасть на пьедестал (%)")
    print(podium_df.to_string(index=False))
