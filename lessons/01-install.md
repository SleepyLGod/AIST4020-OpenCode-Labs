---
layout: default
title: "1. Set Up OpenCode"
parent: "Lab 1: Getting Started with OpenCode"
nav_order: 1
permalink: /lessons/getting-started/install/
---

# 1. Set Up OpenCode

## 1.1 Set Up Your CUHK API Access {#cuhk-api-access}

In this course, we use the CUHK API to access Azure OpenAI. To connect, you need three things:

- **Endpoint:** where OpenCode sends requests.
- **API key:** how you authenticate with CUHK.
- **Model:** `gpt-6-luna` for this lab.

**How much does it cost?** Azure OpenAI charges per token. Each call uses
course credits for both input tokens (what OpenCode sends) and output tokens
(what the model generates). A single prompt in OpenCode can lead to several calls.

**Get your API key.** Sign in to the [CUHK API Portal](https://cuhk-apip.developer.azure-api.net/)
with your course account. Find your AIST4020 subscription and copy its key.
If you don't see the subscription, contact the course staff.

Keep your key private. Enter it only in OpenCode's **API key** field, not in a chat message or a shared file.

## 1.2 Install OpenCode {#install-opencode}

This lab uses **OpenCode CLI 2.2.0**. Follow the
[official installation guide](https://opencode.ai/v2/docs/#cli) for your operating system.
For example, on macOS:

```sh
curl -fsSL https://opencode.ai/v2/install | bash -s -- --version 2.2.0
```

You can check the installed version in a new terminal:

```sh
opencode --version
```

[![OpenCode reports version 2.2.0]({{ '/assets/lab-01/opencode-version.png' | relative_url }})]({{ '/assets/lab-01/opencode-version.png' | relative_url }}){:target="_blank" rel="noopener"}

## 1.3 Connect OpenCode to the CUHK API {#connect-a-model-provider}

**1. Download <a href="{{ '/downloads/opencode.json' | relative_url }}" download="opencode.json">opencode.json</a>.**
This file adds the CUHK endpoint and available models to OpenCode under **AIST4020**. It contains no API key.

**2. Find your global configuration folder.** In the same terminal, run:

```sh
opencode debug paths config
```

[![Terminal showing the OpenCode configuration folder highlighted in red]({{ '/assets/lab-01/cuhk-config-path.png' | relative_url }})]({{ '/assets/lab-01/cuhk-config-path.png' | relative_url }}){:target="_blank" rel="noopener"}

*Example on macOS. Your path may differ depending on your operating system and environment.*
{: .fs-3 }

Open the folder shown in **your terminal**. On macOS, press **Command + Shift + G**
in Finder and paste the path. On Windows, paste it into File Explorer's address bar.

Place the downloaded `opencode.json` inside the folder to make **AIST4020** available across your projects.

*If you already have an `opencode.json` or `opencode.jsonc` inside the folder, merge the AIST4020 provider configuration into your existing file instead of replacing it.*
{: .fs-3 }

**3. Start OpenCode:**

```sh
opencode --standalone
```

With `--standalone`, closing OpenCode also stops its background process. It does
not delete your conversations.

[![OpenCode startup screen with the prompt box and current model]({{ '/assets/lab-01/cuhk-startup.png' | relative_url }})]({{ '/assets/lab-01/cuhk-startup.png' | relative_url }}){:target="_blank" rel="noopener"}

*The model shown at startup may differ.*
{: .fs-3 }

**4. Connect your account.** Enter `/connect` in OpenCode's prompt box, search for **AIST4020**,
and select it. Paste your CUHK API key and press **Enter**.

<div class="connection-screens">
  <figure>
    <a target="_blank" rel="noopener" href="{{ '/assets/lab-01/cuhk-connect.png' | relative_url }}"><img src="{{ '/assets/lab-01/cuhk-connect.png' | relative_url }}" alt="Select AIST4020 in the connection menu"></a>
  </figure>
  <figure>
    <a target="_blank" rel="noopener" href="{{ '/assets/lab-01/cuhk-key.png' | relative_url }}"><img src="{{ '/assets/lab-01/cuhk-key.png' | relative_url }}" alt="Paste your CUHK key in the API key field"></a>
  </figure>
</div>

**5. Select your model.** If the model list doesn't open automatically, enter `/models`.
For this lab, select **gpt-6-luna** under **AIST4020**, then choose **Default**
to use the settings in the course configuration file.

<div class="connection-screens">
  <figure>
    <a target="_blank" rel="noopener" href="{{ '/assets/lab-01/cuhk-model.png' | relative_url }}"><img src="{{ '/assets/lab-01/cuhk-model.png' | relative_url }}" alt="Select gpt-6-luna under AIST4020"></a>
  </figure>
  <figure>
    <a target="_blank" rel="noopener" href="{{ '/assets/lab-01/cuhk-variant.png' | relative_url }}"><img src="{{ '/assets/lab-01/cuhk-variant.png' | relative_url }}" alt="Select the Default variant"></a>
  </figure>
</div>

<details id="nvidia" markdown="1">
<summary>Optional: Use NVIDIA's Free API Instead</summary>

Start OpenCode with `opencode --standalone`. You don't need the course configuration file or a CUHK API key.

1. Choose an available model on [NVIDIA Build](https://build.nvidia.com/models), such as [GLM-5.3-Flash](https://build.nvidia.com/z-ai/glm-5-3-flash). Sign in and select **Generate API Key** under **Build**.

   [![Generate API Key on the NVIDIA Build model page]({{ '/assets/lab-01/nvidia-api-key.png' | relative_url }})]({{ '/assets/lab-01/nvidia-api-key.png' | relative_url }}){:target="_blank" rel="noopener"}

2. In OpenCode, enter `/connect`, select **NVIDIA**, paste your key into the **API key** field, and submit.

   <div class="connection-screens">
     <figure>
       <a target="_blank" rel="noopener" href="{{ '/assets/lab-01/opencode-connect-clean.png' | relative_url }}"><img src="{{ '/assets/lab-01/opencode-connect-clean.png' | relative_url }}" alt="Select NVIDIA in the connection menu"></a>
     </figure>
     <figure>
       <a target="_blank" rel="noopener" href="{{ '/assets/lab-01/opencode-key-clean.png' | relative_url }}"><img src="{{ '/assets/lab-01/opencode-key-clean.png' | relative_url }}" alt="Enter your key in the API key field"></a>
     </figure>
   </div>

3. Enter `/models` and select a model from **NVIDIA**.

   [![The native model picker lists GLM-5.3-Flash from Nvidia separately from OpenCode's free model]({{ '/assets/lab-01/opencode-models-nvidia.png' | relative_url }})]({{ '/assets/lab-01/opencode-models-nvidia.png' | relative_url }}){:target="_blank" rel="noopener"}

You can check the [model configuration guide](https://opencode.ai/v2/docs/models)
if a model is unavailable, or the [provider connection guide](https://opencode.ai/v2/docs/cli/providers)
to connect another service.

*NVIDIA's free API is intended for experimentation. Response times can vary.*

</details>

## 1.4 Try a Hello World Conversation {#try-a-hello-world-conversation}

Paste and send this message:

```text
Hello! What can you help me do? Give me three short examples. Do not run tools.
```

[![Luna replies with three examples of coding tasks]({{ '/assets/lab-01/luna-hello.png' | relative_url }})]({{ '/assets/lab-01/luna-hello.png' | relative_url }}){:target="_blank" rel="noopener"}

Once you see the reply, enter `/exit` to close OpenCode.

{% include lesson-navigation.html previous_url="/lessons/getting-started/" previous_title="Lab 1 Overview" next_url="/lessons/getting-started/explore/" next_title="Prepare Your Project with OpenCode" %}
