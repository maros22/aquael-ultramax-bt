# Flow Heater BT

[Inštalácia](INSTALL.sk.md) · [Snímky karty](screenshots.md)

Ťukni na teplotu vody. Graf zobrazuje posledných šesť hodín z histórie HA. Povolené kúrenie nemusí práve ohrievať vodu. Limit výkonu neudáva spotrebu.

Ak chceš iba ohrievač, v editore vyber **Iba ohrievač** alebo použi túto konfiguráciu.

```yaml
type: custom:aquael-ultramax-card
heater_only: true
```

![Nastavenie dennej teploty](screenshots/controls.jpg)

## Ovládanie Flow Heater BT

1. V **Nastavenia → Zariadenia a služby → AquaEL BT** nájdi správny Flow Heater BT. Otvor možnosti tohto ohrievača, zaškrtni **Povoliť zmeny nastavení ohrievača** a odošli. Pri vypnutí tejto možnosti pôvodné senzory zostanú, ovládacie entity môžu byť nedostupné.
2. Na karte rozbaľ riadok s teplotou vody. Ťukni na **Ovládanie ohrievača**, vyber jednu položku a skontroluj jej aktuálnu hodnotu. Zadaj novú hodnotu a stlač **Uložiť**. Po úspešnom spätnom načítaní sa zobrazí **Uložené**. Ak sa nastavenia medzitým zmenili, otvor okno znova. Pri chybe najprv skontroluj aktuálny stav zariadenia.
3. Zmeny povoľuješ aj pre služby a automatizácie HA. Pri zastavení prietoku sa podľa [výrobcu](https://www.aquael.com/products/aquaristics/smart-aquarium/flow-heater-bt/) ohrievač automaticky vypne. Karta prietok nemeria.

| Ovládanie | Možnosti tejto verzie |
|---|---|
| Kúrenie, alarm kúrenia, zvukové signály | Samostatné prepínače |
| Denná a nočná teplota | 19 až 33 °C, krok 0,1 °C. Vo FIXED sa používa denná hodnota. |
| Maximálny výkon | 50 až 500 W, krok 50 W |
| Režim | FIXED alebo D&N |
| Začiatok a koniec dňa | V D&N na minúty v rámci jedného dňa |
| Prechod | V D&N 15 až 180 minút, krok 15 minút. Oba prechody sa musia zmestiť do dňa. |
| Jednotka ohrievača | °C alebo °F. Nastavenia teplôt na karte zadávaj v °C. |
| Kalibrácia | Len 0,0 a +0,1 °C |

Pri štarte a pravidelnom čítaní sa nastavenia nemenia. Po príkaze integrácia overí výsledok spätným čítaním. Ak sa potvrdenie stratí, príkaz automaticky nezopakuje.

[Príručka výrobcu](https://www.aquael.pl/wp-content/uploads/2026/09/flow-heater-bt_a_multi-2_194.pdf#page=2)
