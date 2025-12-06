import requests
import json

url = "https://api.canopywave.io/v1/chat/completions"

api_key = ""

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}",
}


user_prompt = r"""Consider the definite integral
\[
I = \int_0^1 \frac{\ln(1+x)}{x}\,dx.
\]
Compute the exact value of \(I\).

Please give a concise but complete solution, justifying each step clearly but avoiding unnecessary repetition."""


payload = {
    "model": "deepseek-ai/DeepSeek-Math-V2",
    "messages": [
        {"role": "user", "content": user_prompt}
    ],
    "max_tokens": 64000,
    "temperature": 0.2,
    "stream": True,
}


try:
    response = requests.post(url, headers=headers, json=payload, stream=True, timeout=600)
    response.raise_for_status()

    full_text = []

    for line in response.iter_lines():
        if not line:
            continue

        decoded = line.decode("utf-8").strip()

        if not decoded.startswith("data:"):
            continue

        data = decoded[len("data:"):].strip()

        if data == "[DONE]":
            break
        try:
            chunk = json.loads(data)
        except json.JSONDecodeError:
            continue
        choices = chunk.get("choices")
        if not choices:
            continue

        delta = choices[0].get("delta", {})
        content_piece = delta.get("content")
        if content_piece:
            print(content_piece, end="", flush=True)
            full_text.append(content_piece)

    print("\n\n============================")
    print("complete content：\n")
    print("".join(full_text))

except requests.exceptions.RequestException as e:
    print(f"request error: {e}")
    if isinstance(e, requests.exceptions.HTTPError) and e.response is not None:
        print("status code:", e.response.status_code)
        try:
            print("response schema:", e.response.text[:1000])
        except Exception:
            pass
