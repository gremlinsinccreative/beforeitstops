# Snail-in-the-well proof: 10 m deep, +3 m by day, -2 m by night. Out when height >= 10 during a day.
h=0;day=0
while True:
    day+=1;h+=3;print(f'day {day}: climbs to {h} m',end='')
    if h>=10:print(' -> OUT');break
    h-=2;print(f', night slip to {h} m')
naive=10/(3-2);print('day',day,'| naive answer (10 m / 1 m net per day):',naive)
assert day==8 and naive==10
