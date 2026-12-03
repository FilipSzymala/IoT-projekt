def automate(s):
    return dict(dehumidifier=s['humidity'] > 60,
                humidifier=s['humidity'] < 50,
                purifier=s['pm25'] > 35,
                ac=s['temperature'] > 28 and s['presence'])
