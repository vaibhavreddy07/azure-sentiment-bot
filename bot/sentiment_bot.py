from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential
from botbuilder.core import ActivityHandler, TurnContext
from botbuilder.schema import ChannelAccount

SENTIMENT_EMOJI = {
    "positive": "😊",
    "neutral": "😐",
    "negative": "😟",
    "mixed": "🤔",
}

CAPABILITIES = (
    "Here is what I can do:\n"
    "  • Analyse the sentiment of any message you send me.\n"
    "  • Tell you if the tone is positive, neutral, negative, or mixed.\n"
    "  • Show confidence scores for each sentiment category.\n"
    "  • Respond to commands: help, about, quit.\n\n"
    "Just type something and I will analyse how it feels!"
)

ABOUT = (
    "I am the Azure AI Sentiment Bot. I integrate "
    "Microsoft Bot Framework with Azure AI Language Service "
    "to analyse the sentiment of your messages."
)

class SentimentBot(ActivityHandler):

    def __init__(self, config) -> None:
        super().__init__()
        self._config = config
        self._analytics_client = self._build_client()

    def _build_client(self):
        endpoint = self._config.AZURE_ENDPOINT
        key = self._config.AZURE_KEY
        if not endpoint or not key:
            print("[SentimentBot] WARNING: Azure credentials not set.")
            return None
        return TextAnalyticsClient(
            endpoint=endpoint,
            credential=AzureKeyCredential(key),
        )

    def _analyse_sentiment(self, text: str) -> str:
        if self._analytics_client is None:
            return "Azure credentials are not configured."

        try:
            response = self._analytics_client.analyze_sentiment(documents=[text])
            result = response[0]

            if result.is_error:
                return f"Azure AI error: {result.error.message}"

            sentiment = result.sentiment
            emoji = SENTIMENT_EMOJI.get(sentiment, "🤖")
            scores = result.confidence_scores

            lines = [
                f"{emoji} Overall Sentiment: {sentiment.capitalize()}",
                "",
                "Confidence scores:",
                f"  Positive : {scores.positive * 100:.1f}%",
                f"  Neutral  : {scores.neutral  * 100:.1f}%",
                f"  Negative : {scores.negative * 100:.1f}%",
            ]

            if len(result.sentences) > 1:
                lines.append("")
                lines.append("Sentence breakdown:")
                for i, sentence in enumerate(result.sentences, start=1):
                    lines.append(
                        f"  {i}. {sentence.text.strip()} -> {sentence.sentiment.capitalize()}"
                    )

            return "\n".join(lines)

        except Exception as exc:
            return f"An error occurred: {exc}"

    async def on_members_added_activity(self, members_added, turn_context: TurnContext):
        for member in members_added:
            if member.id != turn_context.activity.recipient.id:
                await turn_context.send_activity(
                    "Welcome to the Azure AI Sentiment Bot!\n\n" + CAPABILITIES
                )

    async def on_message_activity(self, turn_context: TurnContext):
        text = turn_context.activity.text

        if not text or not text.strip():
            await turn_context.send_activity(
                "I received an empty message. Please type something!"
            )
            return

        text = text.strip()
        lower = text.lower()

        if lower in ("help", "?", "/help"):
            await turn_context.send_activity(CAPABILITIES)
            return

        if lower in ("about", "/about"):
            await turn_context.send_activity(ABOUT)
            return

        if lower in ("quit", "exit", "bye", "/quit"):
            await turn_context.send_activity("Goodbye! Come back anytime!")
            return

        result_text = self._analyse_sentiment(text)
        await turn_context.send_activity(result_text)