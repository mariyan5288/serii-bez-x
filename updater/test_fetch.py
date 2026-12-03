import sys, json; sys.path.insert(0, "updater")
import fetch as f
# football-data.org
js = {"matches": [
 {"utcDate": "2026-12-05T15:00:00Z", "status": "SCHEDULED", "homeTeam": {"name": "Manchester United FC"}, "awayTeam": {"name": "Coventry City FC"}, "score": {"fullTime": {}}},
 {"utcDate": "2026-11-28T15:00:00Z", "status": "FINISHED", "homeTeam": {"name": "Arsenal FC"}, "awayTeam": {"name": "Everton FC"}, "score": {"fullTime": {"home": 1, "away": 1}}},
 {"utcDate": "2026-11-29T15:00:00Z", "status": "POSTPONED", "homeTeam": {"name": "A"}, "awayTeam": {"name": "B"}, "score": {"fullTime": {}}}]}
m = f.parse_fd_org(js, "Premier League"); assert len(m) == 2 and m[1]["hg"] == 1 and m[0]["upcoming"]
# odds api
ev = [{"commence_time": "2026-12-05T15:00:00Z", "home_team": "Manchester United", "away_team": "Coventry City", "bookmakers": [
 {"title": "A", "markets": [{"key": "h2h", "outcomes": [{"name": "Manchester United", "price": 1.5}, {"name": "Coventry City", "price": 6.0}, {"name": "Draw", "price": 4.2}]}]},
 {"title": "B", "markets": [{"key": "h2h", "outcomes": [{"name": "Manchester United", "price": 1.6}, {"name": "Coventry City", "price": 5.5}, {"name": "Draw", "price": 4.5}]}]}]}]
o = f.parse_odds_api(ev, "Premier League"); assert o[0]["d"] == 4.5 and o[0]["h"] == 1.6 and o[0]["book"] == "B"
un = f.attach_odds(m, o); assert not un and m[0]["odds"]["d"] == 4.5, (un, m)
# co.uk main
raw = b"Div,Date,Time,HomeTeam,AwayTeam,FTHG,FTAG,FTR,B365H,B365D,B365A\nE2,15/08/2026,15:00,Plymouth,Bristol Rvs,1,1,D,2.1,3.3,3.5\nE2,05/12/2026,15:00,Wigan,Stevenage,,,,2.0,3.4,3.6\n"
r = f.parse_co_uk(f.read_csv(raw), "League One", "Europe/London"); assert r[0]["status"] == "FINISHED" and r[0]["date"].startswith("2026-08-15T14:00") and r[1]["odds"]["d"] == 3.4, r
raw = b"Country,League,Season,Date,Time,Home,Away,HG,AG,Res,PH,PD,PA,MaxH,MaxD,MaxA\nAustria,Bundesliga,2026/2027,01/08/2026,17:00,SK Rapid,Altach,2,2,D,1.8,3.8,4.2,1.9,4.0,4.4\n"
r = f.parse_co_uk(f.read_csv(raw), "Austria Bundesliga", "UTC", home="Home", away="Away", hg="HG", ag="AG"); assert r[0]["hg"] == 2
assert f.season_code(f.datetime(2026, 12, 3, tzinfo=f.timezone.utc)) == "2627" and f.season_code(f.datetime(2027, 3, 1, tzinfo=f.timezone.utc)) == "2627"
for a, b in (("Manchester United FC", "Manchester United"), ("Brighton & Hove Albion FC", "Brighton and Hove Albion"), ("AFC Bournemouth", "Bournemouth"), ("Club Atlético de Madrid", "Atlético Madrid")):
    print(a, "~", b, f.same_team(a, b))
print("все тестове минаха")
