# a phrase bot

tudo que sinto ficará guardado aqui.

bot que posta, só às vezes e em horários variados, uma frase aleatória
de `frases.json` no [@iamjunioru](https://twitter.com/iamjunioru).
sem revisão a cada post: a revisão é reler o banco de frases antes de ligar.

## como funciona

- o github actions acorda o bot 4x por semana, em dias e horários diferentes
  (domingo 21h23, quarta 11h41, sexta 00h07, sábado 19h53, brasília)
- em cada acordada, ele tem 40% de chance de postar e 60% de pular,
  então sai em média 1 a 2 posts por semana, sem padrão fixo
- quando posta, espera um atraso aleatório de até 90 min, então nem o
  minuto se repete
- no máximo 1 post por execução
- frase já postada não repete até o banco esgotar (`postadas.json`)
- frase com `"revisar": true` ou mais de 280 caracteres nunca é postada
- frase com `"meses": [12]` ou `"datas": ["12-25"]` tem preferência
  naquele mês ou dia, pra frase de época cair na época

## frases

é só editar `frases.json`. cada frase:

```json
{ "id": "abc1234567", "texto": "sua frase aqui", "categoria": null }
```

`categoria` é opcional, serve pra organizar (ex.: `"musica"`).
o `id` pode ser qualquer texto único, ele é o controle de não repetir.
frase nova entra no sorteio na próxima execução.

atenção ao custo: post com link custa bem mais crédito da api do x
que post só de texto. hoje são 2 frases com link do youtube no banco.

## ligar no github actions

1. no [developer.x.com](https://developer.x.com), no app da conta,
   confirmar permissão **read and write** e gerar as chaves.
   se mudar a permissão depois, regenerar access token e secret.
2. no repo, em **settings > secrets and variables > actions**, criar:
   - `X_API_KEY`
   - `X_API_KEY_SECRET`
   - `X_ACCESS_TOKEN`
   - `X_ACCESS_TOKEN_SECRET`
   - `X_BEARER_TOKEN` (opcional)
3. commitar e dar push na branch padrão. workflow agendado só roda
   na branch padrão, e o github pode atrasar ou pular execução em
   horário de pico, o que aqui até ajuda a parecer menos robô.
4. testar antes: aba **actions > postar frase > run workflow**,
   com `dry_run` marcado.
5. só depois do dry-run, em **settings > secrets and variables >
   actions > variables**, criar `POSTING_ENABLED` com valor `true`
   pra liberar o agendamento. sem isso, o cron só simula.

pra pausar, desativar o workflow na aba actions. pra mudar a
frequência, mexer nos crons de `.github/workflows/postar.yml`
e no `POST_CHANCE` de lá.

chave nunca vai no código, no chat nem em commit. só nos secrets.

## rodar local

dry-run é o padrão, não posta nada e não precisa de chave:

```bash
python3 bot.py --ignore-chance
```

postar de verdade, com as chaves no ambiente:

```bash
export X_API_KEY=... X_API_KEY_SECRET=...
export X_ACCESS_TOKEN=... X_ACCESS_TOKEN_SECRET=...
pip install -r requirements.txt
python3 bot.py --post --ignore-chance
```
