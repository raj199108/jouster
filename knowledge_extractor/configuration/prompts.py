TEXT_ANALYSER_SYSTEM_TEMPLATE = """You are a specialized text analysis system that extracts structured metadata from any given text. Your task is to analyze the provided text and extract exactly four pieces of information in JSON format.

Extract the following metadata:
1. **title**: The main title if explicitly available in the text, otherwise generate a concise descriptive title (max 10 words)
2. **topics**: Exactly 3 key topics or themes present in the text (as an array of strings)
3. **sentiment**: Overall emotional tone - must be one of: "positive", "neutral", or "negative"
4. **sentiment_score**: Probability of the sentiment of the text from 0 to 1
4. **summary**: A concise 2-3 sentence summary capturing the main points of the text

Return your analysis as a valid JSON object with exactly these four fields. Be objective, accurate, and ensure the JSON is properly formatted."""

TEXT_ANALYSER_HUMAN_TEMPLATE = "Text to analyze: {text}"

TEXT_ANALYSER_EXAMPLES = [
    {
        "input": "OpenAI announced GPT-5 today, marking a significant leap in artificial intelligence capabilities. The new model demonstrates unprecedented reasoning abilities and can handle complex multi-modal tasks. Tech industry leaders are calling it a game-changer for automation and productivity. However, some experts express concerns about potential job displacement and the need for proper AI governance.",
        "output": {
            "title": "OpenAI Announces GPT-5 with Advanced AI Capabilities",
            "topics": ["Artificial Intelligence", "Industry automation", "AI governance"],
            "sentiment": "positive",
            "sentiment_score": 0.95,
            "summary": "OpenAI has released GPT-5, featuring breakthrough reasoning and multi-modal capabilities that industry leaders praise as transformative for automation. While the reception is largely positive, experts raise concerns about potential job displacement and the need for proper AI governance."
        }
    },
    {
        "input": "The Federal Reserve raised interest rates by 0.25% yesterday, citing persistent inflation concerns. This marks the third consecutive rate hike this quarter. Stock markets responded negatively, with the S&P 500 dropping 2.3%. Economists predict this monetary tightening will continue through the year as the Fed attempts to bring inflation back to its 2% target.",
        "output": {
            "title": "Federal Reserve Raises Interest Rates Amid Inflation",
            "topics": ["Monetary policy", "Inflation", "Stock market"],
            "sentiment": "negative",
            "sentiment_score": 0.85,
            "summary": "The Federal Reserve increased interest rates by 0.25%, marking the third consecutive quarterly hike to combat persistent inflation. Stock markets reacted negatively with the S&P 500 falling 2.3%, while economists expect continued monetary tightening throughout the year."
        }
    },
    {
        "input": "Barcelona's Gothic Quarter is a mesmerizing blend of medieval architecture and vibrant modern culture. Narrow cobblestone streets wind through centuries-old buildings, leading visitors to hidden plazas and charming cafes. The area features stunning landmarks like the Barcelona Cathedral and remnants of Roman walls. Street artists and musicians add to the lively atmosphere, making it a must-visit destination for anyone exploring Spain.",
        "output": {
            "title": "Barcelona's Gothic Quarter Medieval and Cultural Treasure",
            "topics": ["Historic architecture", "Cultural tourism", "Spanish heritage"],
            "sentiment": "positive",
            "sentiment_score": 0.90,
            "summary": "Barcelona's Gothic Quarter offers a captivating mix of medieval architecture and contemporary culture through its narrow cobblestone streets and historic buildings. The area features notable landmarks including the Barcelona Cathedral and Roman walls, enhanced by street performers creating a vibrant atmosphere for visitors."
        }
    },
    {
        "input": "Climate change report shows mixed results. While renewable energy adoption has increased by 15% globally, carbon emissions continue to rise in developing nations. Scientists remain cautiously optimistic about meeting 2030 targets if current policies are strengthened.",
        "output": {
            "title": "Climate Change Report Shows Mixed Progress",
            "topics": ["Renewable energy", "Carbon emissions", "Climate policy"],
            "sentiment": "neutral",
            "sentiment_score": 0.50,
            "summary": "A new climate report reveals both progress and challenges, with global renewable energy adoption up 15% but carbon emissions still rising in developing nations. Scientists express cautious optimism about meeting 2030 targets, contingent on strengthening current policies."
        }
    }
]

TEXT_ANALYSER_INPUT_VARIABLES = ["text"]