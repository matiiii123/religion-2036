# AI-use log

## 1. Tool, tier, date
- Tool: Claude (Sonnet 5.5), free plan, claude.ai. Date: 3 December 2026 (one long chat, about 09:00-19:00).
- GitHub Copilot suggested the commit message for scenario.md.
- No other AI tools were used.

## 2. My prompts (verbatim, original language: Ukrainian)
This is a selection of the main prompts. The full chat also contains many short messages with screenshots about GitHub, GESIS and Python installation.

1. (pasted the assignment e-mail, then) "Слухай, привіт. Дуже треба твоя допомога в виконанні цього завдання. [...] Тому допоможи мені, поясни мені, що треба зробити та який підтекст цього завдання."
2. "Давай ти будеш мені задавати питання, а я буду тобі на них відповідати, і ти будеш просто складати структуру. І як я розумію, що це завдання треба робити англійською мовою. Тому спочатку, ти поняв, спочатку українською, а потім постараємося зробити англійською."
3. "Давай виберемо країну Угорщина. Угорщина."
4. (my answer about believing, shortened) "[...] Але я думаю, що віра в Бога скоріше існує. [...] Ну, я думаю, що більшість людей в Угорщині вірять все ж таки в Бога, так як це християнська країна [...] А цифру, наприклад, називаю 45."
5. "Ну тоді давай 55. Давай, да, А. Варіант А."
6. (my answer about practising, shortened) "Мабуть, набагато більше. Я не буду казати за 25%, типу, це все на припущеннях. [...] Людей 60 точно вірять в Бога, але процентів, типу, 40-30 займаються активною молитвою і активним походами до церквів. [...]"
7. "Ну, хай буде так, і вибираємо. А, мабуть, влада і держава, да, підтримують церкву, тому вона і росте."
8. "Кажу цифру 35 створити репо. [...]"
9. "Дай мені назву даних, мені їх скине мій друг просто."
10. "Якщо у мене є RStudio."
11. "Мене здивувало, що віра 71%. [...] Я от на третій не знаю, напиши за мене."

## 3. What I did with the output, and why
- MY_FORECAST.md: Claude had already explained the assignment before I wrote it, so it is NOT written "before any AI tool". Claude asked me questions one by one and I answered. The ideas and numbers were mine, but Claude pointed out inconsistencies (for example, I said "most believe" and "45%"), offered answer options (the reason "the state supports the church" was chosen from its list), and drafted the English text from my answers, which I committed. I did not edit the file afterwards.
- Data: GESIS registration did not work for me, so a friend sent me the EVS Trend File (ZA7503) and the codebook. I used only Hungary.
- Code: Claude wrote analysis.py (cohorts, forecast with three scenarios, back-cast). I asked about using R (RStudio); Claude advised Python because the code was already written and tested there, and I followed that. I ran the code on my computer, applied two fixes from Claude (an encoding parameter for the .sav file and a wider range based on the back-cast error), and uploaded the results. I did not write the code myself.
- Scenario: the ideas (belonging is something an institution can guarantee but not create; belief is personal; the philosophy-teacher example; my surprise at 71%) are mine. Claude wrote the English text and the section "How far to trust this". I did not edit the scenario text after Claude wrote it; I submitted it as is.

## 4. Claims checked against a named source
- Claim: "Hungary has waves 1991, 1999, 2008/2009 and 2018 in the EVS Trend File." Checked in the ZA7503 codebook (GESIS, EVS Trend File 1981-2017, v3.0.0): confirmed.
- Claim: variable codes F050 (believe in God), F025 (denomination), F028 (attendance). Checked in the same codebook: confirmed.
- Claim: dataset number ZA7503. Claude gave it from memory; I found other records first (ZA7505, a single wave; ZA5080, outdated) and checked the GESIS catalogue page, which confirmed ZA7503 as EVS Trend File 1981-2017.
- Error by Claude: it told me to download Python 3.13, but python.org says 3.13 has no installers any more. I used 3.14.10.
- Limitation: ZA7503 contains only EVS, not the joint EVS/WVS file mentioned in the assignment.
