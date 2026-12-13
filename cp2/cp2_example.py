import os
from cp2 import table, search, H

K, L = 2**12, 2**6

salt = os.urandom(14)
tb = table(K, L, salt)

msg = os.urandom(32)
target = H(msg)

ok, preimage, attempts = search([target], L, [salt], [tb])

print("=" * 60)
print("                 ПРИКЛАД ВИКОНАННЯ АТАКИ")
print("=" * 60)

print("\nПараметри атаки:")
print(f"  Кількість ланцюгів (K):       {K}")
print(f"  Довжина ланцюгів (L):         {L}")
print(f"  Розрядність гешу (n):         16 біт")

print("\nВхідні дані:")
print(f"  Початкове повідомлення:       {msg.hex()}")
print(f"  Геш-значення (16 біт):        {target:04x}")

print("\nРезультат атаки:")
print(f"  Прообраз знайдено:            {'Так' if ok else 'Ні'}")

if ok:
    print(f"  Знайдений прообраз:           {preimage.hex()}")
    print(f"  Геш прообразу:                {H(preimage):04x}")
    print(f"  Перевірка коректності:        {'Успішна' if H(preimage) == target else 'Помилка'}")

print(f"  Кількість перевірок таблиці:  {attempts}")

print("\n" + "=" * 60)
