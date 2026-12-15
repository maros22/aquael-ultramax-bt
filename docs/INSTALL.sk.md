# AquaEL UltraMax BT v Home Assistante

[Späť na projekt](../README.md) · [Galéria úzkej karty](screenshots.md) · [Stiahnuť ZIP z GitHubu](https://github.com/maros22/aquael-ultramax-bt/archive/refs/heads/main.zip)

Integrácia **0.3.0** komunikuje s filtrom cez Bluetooth a vytvorí 21 entít. Voliteľná karta **1.3.0** ich zobrazí na jednom paneli. Na začiatku stačí nainštalovať integráciu. Nové zariadenie je predvolene v režime iba na čítanie.

## Pred inštaláciou

- Zálohuj konfiguráciu Home Assistanta. Priečinok s `configuration.yaml` v tomto návode označujeme ako `/config`.
- Skontroluj [Bluetooth v Home Assistante](https://www.home-assistant.io/integrations/bluetooth/). Použi miestny adaptér alebo [ESPHome Bluetooth Proxy](https://esphome.io/components/bluetooth_proxy/) s podporou aktívnych pripojení a voľným miestom na spojenie. Samotné zachytávanie vysielania nestačí.
- Zatvor mobilnú aplikáciu AquaEL, aby uvoľnila spojenie s filtrom.

## 1. Nainštaluj integráciu

Zvoľ jednu z nasledujúcich možností. Ide o vlastnú integráciu pre Core. V obchode s doplnkami ju nenájdeš.

### Cez HACS

1. V HACS otvor **⋮ → Vlastné repozitáre** (Custom repositories).
2. Vlož `https://github.com/maros22/aquael-ultramax-bt` a vyber typ **Integration**.
3. Pridaj repozitár. Vyhľadaj **AquaEL UltraMax BT** a stiahni ho.
4. Reštartuj Home Assistant Core. Kartu pridaj samostatne podľa kroku 3.

[Postup pre vlastné repozitáre v HACS](https://www.hacs.xyz/docs/faq/custom_repositories/)

### Ručne z GitHubu

1. V [repozitári](https://github.com/maros22/aquael-ultramax-bt) vyber **Code → Download ZIP**. Rozbaľ archív a otvor jeho hlavný priečinok.
2. Skopíruj celý priečinok `custom_components/aquael_bt` do `/config/custom_components/`. Ak cieľový priečinok ešte neexistuje, vytvor ho.
3. Skontroluj, či existujú `/config/custom_components/aquael_bt/manifest.json`, `brand/icon.png` a `translations/sk.json` v rovnakej integrácii. Ak chceš aj kartu a ešte nemáš priečinok `/config/www`, vytvor ho teraz.
4. Reštartuj Home Assistant Core. Počas reštartu na chvíľu nebudú fungovať automatizácie.

Ak máš spoločný inštalačný ZIP `aquael-ultramax-bt-0.3.0.zip`, obsahuje priamo priečinky `custom_components` a `www`. Zlúč ich obsah s existujúcimi priečinkami v `/config`. Zachovaj súbory ostatných integrácií a kariet. Potom pokračuj reštartom, pridaním filtra a registráciou karty.

## 2. Pridaj filter a over údaje

V **Nastavenia → Zariadenia a služby** potvrď nájdený filter. Ak sa neobjaví, použi **Pridať integráciu → AquaEL UltraMax BT**. Vyber adresu Bluetooth príslušného filtra alebo ju zadaj ručne. Aj pri ručnom zadaní musí byť filter v dosahu.

Otvor zariadenie a skontroluj 21 entít, najmä výkon cez deň a v noci, denný harmonogram a štyri časovače kŕmenia. Integrácia stav načíta pri štarte a potom približne každé dve minúty. Pri štarte nemení nastavenia ani hodiny filtra.

## 3. Pridaj úzku kartu

1. Z rozbaleného projektu skopíruj `www/aquael-bt/aquael-card.js` do `/config/www/aquael-bt/aquael-card.js`. Môžeš si aj priamo [uložiť súbor JavaScript](https://raw.githubusercontent.com/maros22/aquael-ultramax-bt/main/www/aquael-bt/aquael-card.js). Zachovaj koncovku `.js`. Ak si práve prvýkrát vytvoril `www`, reštartuj Core.
2. V **Nastavenia → Ovládacie panely → ⋮ → Zdroje** pridaj zdroj typu **Modul JavaScript** s adresou `/local/aquael-bt/aquael-card.js?v=1.3.0`. Ak nevidíš Zdroje, zapni v profile pokročilý režim. Pri správe cez YAML postupuj podľa [dokumentácie HA](https://developers.home-assistant.io/docs/frontend/custom-ui/registering-resources/).
3. Obnov stránku, otvor úpravy panela, v úzkom stĺpci vyber **Pridať kartu → Ručne** a vlož tento kód.

```yaml
type: custom:aquael-ultramax-card
```

Ak používaš jeden filter s pôvodnými identifikátormi entít, karta si ho vyhľadá. Pre samostatnú záložku je pripravený [príklad celého zobrazenia](../examples/view.yaml). Pridaj ho ako nové zobrazenie, aby si zachoval ostatné záložky.

### Dva filtre a vlastné názvy

1. V editore prvej karty vyber jej zariadenie a ulož výber. Karta si zapamätá identifikátor zariadenia v HA. Výber nahradí ručný `prefix` aj vlastné priradenia `entities`.
2. Druhý filter pridaj cez **Nastavenia → Zariadenia a služby → Pridať integráciu → AquaEL UltraMax BT**. Každý filter má vlastnú adresu Bluetooth, 21 entít a samostatné povolenie na ovládanie.
3. Vlož ďalšiu kartu a vyber v nej druhé zariadenie. Ak používaš zobrazenie typu Panel, vytvor pre druhý filter ďalšiu záložku. V zobrazení so sekciami môžu byť obe karty vedľa seba.
4. Ako správca ťukni na ceruzku pod **UltraMax BT 2000**, zadaj napríklad **Ľavý filter** a ulož. Pre druhý filter môžeš nastaviť **Pravý filter**. Pôvodný názov obnovíš uložením prázdneho poľa.

Názov zariadenia sa zmení v celom Home Assistante pre všetkých používateľov. Nadpis modelu, identifikátory entít aj nastavenia vo filtri zostanú rovnaké. Pomenovanie funguje aj v režime iba na čítanie. Ak priradené zariadenie chýba, karta ho nenahradí iným filtrom.

Dva filtre sme overili v simulácii. Na fyzickom filtri sme skontrolovali zobrazenie karty, výber zariadenia a formulár názvu bez uloženia zmeny.

### Vlastná fotografia, jazyk a ručné nastavenie

Predvolene sa použije pribalená ikona a jazyk profilu. Na [snímkach](screenshots.md) je české rozhranie s voliteľnou fotografiou. Karta aj integrácia podporujú slovenčinu, češtinu, angličtinu, nemčinu, francúzštinu, poľštinu a maďarčinu.

V nasledujúcom príklade nechaj len riadky, ktoré potrebuješ. Pri viacerých filtroch nahraď `ultramax_bt_aa_bb` spoločnou časťou identifikátorov svojho filtra. Napríklad z `switch.ultramax_bt_aa_bb_filtracia` použiješ časť medzi bodkou a `_filtracia`. Premenované entity môžeš priradiť jednotlivo podľa [zoznamu kľúčov](entities.md).

```yaml
type: custom:aquael-ultramax-card
language: sk
compact: true
prefix: ultramax_bt_aa_bb
image: /local/aquael-bt/moj-filter.jpg
entities:
  filtration: switch.moj_filter
```

Pre vlastnú fotografiu ulož súbor do `/config/www/aquael-bt/moj-filter.jpg`. Súbory v `www` sú prístupné aj bez prihlásenia každému, kto dosiahne ich adresu. Nevkladaj tam súkromné údaje.

Bodka napravo od **Bluetooth** je zelená, keď má Home Assistant dostupný stav prepínača filtrácie. Pri výpadku spojenia s HA alebo nedostupnom stave je červená. Aj vypnutá filtrácia môže mať zelenú bodku. Výpadok Bluetooth sa prejaví po ďalšom čítaní, zvyčajne do dvoch minút.

## 4. Zapni ovládanie, ak ho chceš používať

Pri integrácii otvor **Konfigurovať → Povoliť zmeny nastavení filtra** a ulož. Samotné povolenie nezmení nastavenia filtra. Povolí však aj príkazy z automatizácií vrátane vypnutia filtrácie.

Na karte otvor ovládanie alebo ťukni na hodnotu. Uprav jednu položku, ulož ju a počkaj na spätné načítanie. Pri strate potvrdenia najprv skontroluj stav, pretože filter už mohol príkaz vykonať. Vypnutie filtrácie na karte vyžaduje ďalšie potvrdenie. Priamy príkaz na entitu ho obchádza. Integrácia sama filtráciu znovu nezapne.

| Prúdenie | Nastaviteľný výkon | Perióda |
| --- | --- | --- |
| Konštantné | denný a nočný | zamknutá |
| Pulzné | denné a nočné minimum a maximum | 14 až 60 s |
| Plynulé vlnenie | zamknutý | zamknutá |
| Prerušované | zamknutý | 14 až 60 s |

Výkon je nastavenie v rozsahu 50 až 100 %. Skutočný prietok vody karta nemeria. Filter hodnoty zaokrúhľuje. V režime D&N nastav začiatok a koniec dňa a prechod od 10 do 20 minút. Režim FIXED používa konštantné nastavenie. Čas sa riadi hodinami filtra.

Pri kŕmení nastav výkon od 30 do 50 %. Každý zo štyroch časovačov má vlastný čas a samostatný prepínač. Okamžité spustenie cyklu prepínačom režimu kŕmenia nie je overené.

## Aktualizácia a riešenie problémov

- Integráciu aktualizuj pôvodným spôsobom a reštartuj Core. Kartu aktualizuj výmenou súboru a zmenou čísla verzie v existujúcom zdroji. Nepridávaj ho druhýkrát.
- Pri nedostupnom filtri zatvor aplikáciu v telefóne, skontroluj dosah a voľné pripojenia proxy. Počkaj na ďalšie načítanie.
- Pri chybe `Custom element doesn't exist` skontroluj cestu, koncovku, typ zdroja a obnov stránku bez vyrovnávacej pamäte. Pri chýbajúcich hodnotách skontroluj prefix a identifikátory entít.
- Ak sa nezobrazí ikona, over oba súbory PNG v `aquael_bt/brand` a po ich pridaní reštartuj Core. Potom obnov stránku.
- Pri návrate k staršej verzii obnov súbory aj adresu zdroja zo zálohy. Odinštalovanie nevráti nastavenia zapísané do filtra.

Fyzicky sme na UltraMax BT 2000 overili objavenie, čítanie, opätovné pripojenie a zmenu času vypnutého časovača s návratom na pôvodný čas. Ďalšie príkazy sme skúšali v simulátore. Pri [hlásení problému](https://github.com/maros22/aquael-ultramax-bt/issues) uveď model, firmvér, verziu Core a spôsob pripojenia. Odstráň adresy Bluetooth, súkromné odkazy a prihlasovacie údaje.
