# Movoru Renderer

Say what should happen, and your AI draws the film on a graphics card in Google Colab. It works with every AI that can run commands or that accepts custom connectors, on your computer, on a website or in a cloud.

[**Open Movoru Renderer in Google Colab**](https://colab.research.google.com/github/zilemm/movoru-renderer/blob/main/Movoru-JDUYVDKF.ipynb)

1. In Colab choose **Runtime**, **Change runtime type**, **T4 GPU**, and press play.
2. The screen asks where your AI works:

| Your AI works | What you do |
|---|---|
| on your computer | Press **Copy key** and paste the key into your AI. It starts with `movoru-`. If you have no Movoru skill yet, also give it the file [`Movoru-Renderer-AI.md`](Movoru-Renderer-AI.md). |
| on a website or in a cloud | Press **Copy link**. In the settings of your AI find Connectors, Plugins or MCP servers, add a custom one, paste the link and choose no sign-in. Then start a new chat, switch it on and write: Use Movoru Renderer. |

3. Say what you want to see. The film comes back into your chat.

The screen in Colab shows where your film is: graphics card, private link, your AI, drawing, film.

## If it does not connect

| What you see | What it means | What helps |
|---|---|---|
| "This network does not let you out", "blocked", "host not allowed" | The cloud your AI works in only opens addresses from a list. The renderer is fine. | Use the link, not the key. |
| "The cloud workspace reached its session limit" | The AI app has used up its own computer time. It never got as far as the renderer. | Wait until the app gives you a new session, or use another AI. With the link the AI does not need that workspace at all. |
| "does not take this key", "no longer works" | The cell in Colab was stopped or started again. | Copy the new key or link from the screen. In the AI's settings, replace the old link. |
| Your AI does not know "Movoru Renderer" | The connector is not switched on in this chat. | Switch it on, or start a new chat. |

Some AI apps only offer custom connectors in certain plans, or a workspace owner has to allow them.

## Good to know

- Whoever has the key or the link can run programs on your Colab machine until you stop the cell. Give them to nobody else. You get new ones each time you press play.
- Google does not allow remote control on free Colab and may end a free session without warning. The notebook is meant for Colab with compute units, which you buy from Google.
- The machine is temporary. Save your film before you stop it.

Font on the start screen: Archivo, SIL Open Font License 1.1, https://openfontlicense.org. Glass on the start screen: Liquid Glass UI by Bilal Abdullah Gürşen, MIT License. All notices are in [LICENSES.md](LICENSES.md). Movoru is not connected with Google or with the makers of any AI.
