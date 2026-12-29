# Baixador de Vídeos

App desktop (Windows) para uso interno na Hostweb: baixa vídeos do YouTube, Instagram e TikTok (qualquer site suportado pelo yt-dlp) em MP4, extrai áudio em MP3, com fila de downloads simultâneos e histórico persistente.

## Stack

Python 3.12 · PySide6 (Qt) · yt-dlp (biblioteca) · ffmpeg (bundled) · deno (bundled, JS runtime) · bgutil-pot (bundled, provedor de PO Token) · SQLite · PyInstaller

## Setup de desenvolvimento

```powershell
.\build_scripts\setup_dev.ps1
.\.venv\Scripts\Activate.ps1
```

Dependências binárias que precisam existir antes de rodar (não versionadas no git — baixe manualmente se a pasta `resources\` vier vazia):

| Ferramenta | Onde colocar | Onde baixar |
|---|---|---|
| ffmpeg | `resources\ffmpeg\ffmpeg.exe` | build estático 64-bit em https://www.gyan.dev/ffmpeg/builds/ (release "essentials") — extraia o zip e copie só o `ffmpeg.exe` |
| deno | `resources\deno\deno.exe` | https://github.com/denoland/deno/releases (asset `deno-x86_64-pc-windows-msvc.zip`) — necessário para o yt-dlp decifrar assinaturas de vídeos atuais |
| bgutil-pot | `resources\bgutil-pot\bgutil-pot.exe` | https://github.com/jim60105/bgutil-ytdlp-pot-provider-rs/releases (asset `bgutil-pot-windows-x86_64.exe`) — servidor local que gera PO Tokens |

O plugin Python do bgutil-pot (`resources\bgutil-pot\plugin\yt_dlp_plugins\...`) já vem versionado no repositório (são só arquivos `.py`, extraídos do `bgutil-ytdlp-pot-provider-rs.zip` da mesma release acima).

## Rodar em desenvolvimento

```powershell
python main.py
```

Ao iniciar, o app sobe automaticamente o servidor local `bgutil-pot` (porta 4416) e o encerra ao fechar — não precisa rodar nada manualmente.

## Testes

```powershell
pytest
```

## Gerar o executável (build)

```powershell
.\build_scripts\build.ps1
```

O build usa `--distpath`/`--workpath` fora da pasta do projeto (`C:\Build\baixador-youtube`)
porque o projeto vive dentro do OneDrive — isso evita lentidão e conflitos de sincronização
durante o build do PyInstaller. O executável final fica em
`C:\Build\baixador-youtube\dist\BaixadorYoutube\BaixadorYoutube.exe`.

## Manutenção periódica (importante)

O YouTube muda seu backend com frequência e isso quebra o `yt-dlp` periodicamente.
Quando os downloads pararem de funcionar (erro `HTTP 403: Forbidden` é o sintoma
mais comum), tente primeiro um build "nightly" — a versão stable do yt-dlp
costuma ficar semanas atrás das correções mais recentes para os bloqueios do
YouTube:

```powershell
.\.venv\Scripts\Activate.ps1
pip install --pre -U yt-dlp
pytest
# baixe 1 vídeo real pela UI pra confirmar antes de seguir
```

Se resolver, atualize a versão fixada em `requirements.txt` (comentário no
próprio arquivo explica o porquê da versão fixa) e gere um novo build:

```powershell
.\build_scripts\build.ps1
```

Vale também checar periodicamente por uma versão nova do `bgutil-pot`
(https://github.com/jim60105/bgutil-ytdlp-pot-provider-rs/releases) — é a peça mais nova e a que mais muda
nesse ecossistema.

### Histórico: bloqueio "SABR" do YouTube (contornado em 2026-08-19)

Vídeos atuais/populares chegaram a falhar com `HTTP Error 403: Forbidden` mesmo
com ffmpeg, deno e o provedor de PO Token funcionando corretamente. Causa raiz:
o YouTube passou a forçar "SABR streaming" nos clientes com suporte a PO Token
no yt-dlp stable, quebrando a extração de URLs diretas
([issue #12482](https://github.com/yt-dlp/yt-dlp/issues/12482)). Resolvido
fixando o `yt-dlp` num build nightly mais recente — mantenha esse hábito de
checar o nightly sempre que o 403 voltar a aparecer. Desde 2026-12-29 o pin é a
stable 2026.12.12, testada com downloads reais (ver `requirements.txt`).

## Limpeza de metadados

Por padrão (configurável em Configurações → "Remover metadados dos arquivos
baixados"), todo arquivo final passa por um remux via ffmpeg (`-map_metadata -1
-map_chapters -1 -c copy`, sem reencodar) que apaga título, autor, comentários
e qualquer tag que identifique a origem do arquivo (ex.: o `handler_name` que o
YouTube grava identificando "ISO Media file produced by Google Inc." vira o
genérico `VideoHandler`/`SoundHandler`). Campos puramente estruturais do
container (`major_brand`, `encoder` do próprio ffmpeg) continuam presentes
porque são exigidos para o arquivo ser um MP4/MP3 válido — não identificam
origem, título ou autor. Ver `app/core/metadata_cleaner.py`.

## Suporte a outros sites (Instagram, TikTok, etc.)

O download em si (`app/core/downloader.py`) não sabe nem precisa saber qual
site é — o yt-dlp detecta pela URL e usa o extractor certo automaticamente.
Isso já cobre milhares de sites, não só os citados na interface. Duas
diferenças práticas em relação ao YouTube:

- **Qualidade única**: Instagram/TikTok normalmente só oferecem uma faixa de
  qualidade (sem os vários tamanhos do YouTube). Por isso as opções
  "1080p"/"720p"/"480p" sempre terminam com um fallback `/best` sem filtro —
  pedir "1080p" num vídeo que só existe em outra resolução baixa o que
  estiver disponível em vez de falhar.
- **Conteúdo privado do Instagram** (stories, contas privadas) exige cookies
  de uma sessão logada — ver a próxima seção sobre a limitação de Chrome/Edge.

**Status testado com downloads reais (2026-08-24):**

| Site | Status |
|---|---|
| YouTube | Funcionando (ver seção sobre o bloqueio SABR acima) |
| Instagram | Funcionando — testado ponta a ponta (extração + download + limpeza de metadados) |
| TikTok | **Instável no momento** — o extractor do yt-dlp está com falha intermitente ("Unable to extract universal data for rehydration"), um bloqueio do próprio TikTok ainda sem correção estável no yt-dlp ([issue #16984](https://github.com/yt-dlp/yt-dlp/issues/16984)). Instalamos `curl_cffi` (impersonation de navegador) para ajudar, mas não eliminou o problema sozinho. Mesma recomendação do bloqueio do YouTube: tente atualizar para um nightly mais recente (`pip install --pre -U yt-dlp`) periodicamente — é uma questão de tempo até o yt-dlp acompanhar a mudança do TikTok. |

## Outras limitações conhecidas (MVP)

- Sem download de playlists/canais/perfis inteiros (só um vídeo por vez).
- Cookies do navegador (Configurações → "Cookies do navegador") são
  necessários para conteúdo privado/restrito do Instagram e ajudam com
  bloqueios do YouTube, mas Chrome/Edge recentes usam criptografia
  ("App-Bound Encryption") que o yt-dlp ainda não consegue ler de forma
  confiável nesta máquina — funciona melhor com Firefox, se instalado.
