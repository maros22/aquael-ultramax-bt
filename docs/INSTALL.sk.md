# AquaEL BT pre Home Assistant

Filter **UltraMax BT 2000** a ohrievač **Flow Heater BT** fungujú samostatne aj spolu. Potrebuješ Bluetooth adaptér v HA alebo ESPHome Bluetooth Proxy s voľným aktívnym pripojením.

[Karta 1.5.2](https://github.com/maros22/aquael-ultramax-bt/releases/tag/card-v1.5.2) · [Integrácia 0.5.0](https://github.com/maros22/aquael-ultramax-bt/releases/tag/v0.5.0) · [Snímky karty](screenshots.md)

## Inštalácia

1. Stiahni [spoločný ZIP](https://github.com/maros22/aquael-ultramax-bt/releases/download/card-v1.5.2/aquael-ultramax-bt-0.5.0-card-1.5.2.zip). Priečinky `custom_components` a `www` zlúč s existujúcimi priečinkami vedľa `configuration.yaml`. Zachovaj ostatné súbory a reštartuj Home Assistant Core.
2. Zavri aplikáciu AquaEL v telefóne. V **Nastavenia → Zariadenia a služby** potvrď nájdené zariadenie alebo vyber **Pridať integráciu → AquaEL BT**. Každé zariadenie pridaj zvlášť.
3. V **Nastavenia → Ovládacie panely → ⋮ → Zdroje** pridaj **Modul JavaScript** s adresou `/local/aquael-bt/aquael-card.js?v=1.5.2`. Ak Zdroje nevidíš, zapni v profile pokročilý režim. Obnov stránku.
4. Na paneli vyber **Upraviť → Pridať kartu → Manuálne** a vlož tento kód.

```yaml
type: custom:aquael-ultramax-card
compact: true
```

**Cez HACS** môžeš namiesto kroku 1 pridať `https://github.com/maros22/aquael-ultramax-bt` ako vlastný repozitár typu **Integrácia**. Stiahni integráciu cez HACS a [ZIP karty](https://github.com/maros22/aquael-ultramax-bt/releases/download/card-v1.5.2/aquael-card-1.5.2.zip) rozbaľ vedľa `configuration.yaml`. Reštartuj Core a pokračuj krokom 2.

## Ovládanie

- Nové zariadenie najprv iba číta údaje. Porovnaj ich s aplikáciou. V **AquaEL BT → Nastaviť** povoľ zmeny pre konkrétne zariadenie. Tým povolíš aj príkazy z automatizácií vrátane vypnutia filtrácie a kúrenia.
- Pre každý filter použi jednu kartu. V editore vyber zariadenia. Ceruzkou pod názvom modelu môže správca premenovať filter v HA.
- Bez ohrievača sa riadok s teplotou nezobrazí. Pri jednom filtri a jednom ohrievači sa ukáže automaticky. Pri viacerých zariadeniach vyber v editore príslušný ohrievač. [Nastavenia ohrievača](FLOW.sk.md)
- Zelená bodka znamená dostupné zariadenie aj pri vypnutej filtrácii. Pri výpadku skontroluj aplikáciu v telefóne, dosah a voľné spojenie proxy. Údaje sa obnovujú približne každé dve minúty.

## Aktualizácia karty z verzie 1.5.0 alebo 1.5.1

Ak máš integráciu 0.5.0, stačí rozbaliť [ZIP karty 1.5.2](https://github.com/maros22/aquael-ultramax-bt/releases/download/card-v1.5.2/aquael-card-1.5.2.zip) vedľa `configuration.yaml`. Uprav existujúci zdroj podľa kroku 3 a obnov stránku. Core nemusíš reštartovať a YAML môže zostať rovnaký.

## Aktualizácia staršej integrácie

Zálohuj pôvodné súbory. Aktualizuj integráciu aj kartu, reštartuj Core a uprav adresu existujúceho zdroja podľa kroku 3. Ponechaj jeden zdroj a obnov stránku. Pôvodný typ karty aj nastavenia filtrov zostávajú zachované.
