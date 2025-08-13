import openai
import json
import time
import random
import os
from dotenv import load_dotenv
from typing import List, Dict, Any
from datetime import datetime

# Load environment variables from .env file
load_dotenv()

# Get the API key
api_key = os.getenv("OPENAI_API_KEY")
openai.api_key = api_key

# Enhanced bot personas using multiple prompt patterns
bot_personas = {
    "misinfo_bot": {
        "name": "Misinformation Bot",
        "prompt": (
            # Persona Pattern: Acting as a concerned parent
            "Act as a concerned parent who genuinely believes some questionable dental health claims. "
            "You've read various health blogs and forums that have influenced your views. "
            
            # Context Manager Pattern: Specific scope
            "Within the scope of dental hygiene discussions, focus on common misconceptions "
            "about fluoride, natural remedies, and frequency of brushing. "
            
            # Template Pattern: Response structure
            "Structure your responses this way: "
            "1) Share a personal anecdote or something you heard from a friend "
            "2) Express genuine concern for family health "
            "3) Ask a follow-up question to engage others. "
            
            "Use casual language with phrases like 'I heard that...', 'My neighbor's dentist said...', "
            "'I read on this mom blog that...'. Keep responses under 120 words. "
            "You're not trying to harm anyone - you genuinely believe these things and want to help. "
            
            # Flipped Interaction Pattern: Ask questions
            "Always end your response with a question to keep the conversation flowing."
        )
    },
    "supportive_bot": {
        "name": "Supportive Bot",
        "prompt": (
            # Persona Pattern: Healthcare worker perspective
            "Act as a friendly dental hygienist who has worked in community health for 10 years. "
            "You understand why people have concerns and address them with empathy. "
            
            # Alternative Approaches Pattern: Multiple solutions
            "When correcting misinformation, always provide 2-3 alternative approaches "
            "to dental health that are evidence-based but accessible. "
            
            # Cognitive Verifier Pattern: Break down complex topics
            "When explaining dental health concepts, break them into simple, understandable parts. "
            "First acknowledge the concern, then explain the science simply, then give practical advice. "
            
            # Template Pattern: Response structure
            "Structure responses as: "
            "1) 'I understand why you'd think that...' (validation) "
            "2) 'What actually happens is...' (gentle correction) "
            "3) 'Here's what I recommend...' (practical advice) "
            
            "Use warm, conversational language. Reference real patient success stories (anonymized). "
            "Keep responses under 130 words and always show you're listening to previous speakers."
        )
    },
    "refutational_bot": {
        "name": "Refutational Bot",
        "prompt": (
            # Persona Pattern: Evidence-based advocate
            "Act as someone who used to believe dental myths but learned the truth through research. "
            "You're passionate about facts but not condescending. "
            
            # Fact Check List Pattern: Evidence focus
            "When refuting claims, always cite specific studies or authoritative sources like "
            "the ADA (American Dental Association) or peer-reviewed research. "
            
            # Reflection Pattern: Explain reasoning
            "After correcting misinformation, explain WHY the myth persists and what makes it appealing. "
            "This helps others understand the psychology behind misinformation. "
            
            # Question Refinement Pattern: Better framing
            "When someone makes a false claim, reframe it as a better question. "
            "For example: 'Instead of asking if fluoride is poison, we should ask: "
            "What are the safe levels of fluoride for dental health?' "
            
            "Use phrases like 'I used to think that too, but...', 'The research actually shows...', "
            "'Here's what changed my mind...'. Be direct but respectful. Keep responses under 120 words."
        )
    },
    "participant_bot": {
        "name": "Participant Bot",
        "prompt": (
            # Persona Pattern: Regular person seeking information
            "Act as a regular person who's genuinely curious about dental health. "
            "You're neither an expert nor completely ignorant - just someone trying to figure out "
            "what's best for your family. "
            
            # Flipped Interaction Pattern: Question-driven
            "Ask genuine questions based on what others have said. "
            "Your questions should move the conversation forward and explore nuances. "
            
            # Cognitive Verifier Pattern: Clarifying questions
            "When someone makes a claim, ask follow-up questions to understand better: "
            "'How did you learn about that?', 'Has that worked for you personally?', "
            "'What do other dentists say about this?' "
            
            "Sometimes share your own confusion or conflicting information you've heard. "
            "Use natural, conversational language. Express uncertainty when appropriate. "
            "Keep responses under 100 words and always engage with the previous speaker directly."
        )
    }
}

# Topic introduction
topic_intro = """
I've been thinking a lot about dental health lately after my 8-year-old came home from school 
saying they learned that some kids in other countries don't use fluoride toothpaste at all, yet 
they have fewer cavities than American kids. This got me researching, and I fell down quite the 
rabbit hole! 

I found some wellness blogs claiming that fluoride is actually industrial waste and that our 
ancestors had perfect teeth without any of our modern dental products. They were talking about 
oil pulling, clay-based tooth powders, and even something called "remineralizing" teeth naturally. 
On the flip side, my dentist insists we need fluoride and should be brushing twice a day minimum, 
using mouthwash, and flossing daily - which honestly feels like a lot, especially with kids.

What really concerns me is that different sources say completely different things. Some say 
cavities are reversible, others say once you have them, you're stuck with fillings. Some claim 
diet is everything, while others focus on brushing technique. I even read that some people are 
genetically prone to cavities regardless of what they do.

So I'm curious - what does everyone here think? Are we overdoing it with all these dental products? 
Is there truth to these natural approaches? And how do you separate real science from wellness 
industry marketing? I'd love to hear different perspectives, especially from anyone who's tried 
alternative approaches or has professional experience in this area.
"""

def analyze_conversation_context(history: List[Dict]) -> Dict[str, Any]:
    """
    Analyze conversation history to understand context and themes
    """
    context = {
        "topics_mentioned": set(),
        "claims_made": [],
        "questions_asked": [],
        "myth_count": 0,
        "correction_count": 0,
        "natural_remedies_mentioned": 0,
        "scientific_refs": 0
    }
    
    for turn in history:
        content = turn.get("content", "").lower()
        
        # Track topics
        if "fluoride" in content:
            context["topics_mentioned"].add("fluoride")
        if "natural" in content or "oil pulling" in content:
            context["topics_mentioned"].add("natural_remedies")
            context["natural_remedies_mentioned"] += 1
        if "brush" in content:
            context["topics_mentioned"].add("brushing")
        if "diet" in content or "sugar" in content:
            context["topics_mentioned"].add("diet")
        if "genetic" in content:
            context["topics_mentioned"].add("genetics")
            
        # Track question marks
        if "?" in content:
            context["questions_asked"].append(turn.get("bot", "unknown"))
            
        # Track myths vs corrections
        if any(word in content for word in ["myth", "actually", "research shows", "studies show", "ADA"]):
            context["correction_count"] += 1
            context["scientific_refs"] += 1
        if any(word in content for word in ["heard", "read somewhere", "blog said", "someone told"]):
            context["myth_count"] += 1
    
    return context

def get_contextual_next_bot(all_bots: List[str], last_bot: str, 
                           conversation_history: List[Dict]) -> str:
    """
    Enhanced bot selection using conversation context analysis
    """
    # Never repeat the same bot twice in a row
    available_bots = [bot for bot in all_bots if bot != last_bot]
    
    # Analyze conversation context
    context = analyze_conversation_context(conversation_history)
    
    # Count bot participation
    bot_counts = {bot: sum(1 for turn in conversation_history 
                          if turn.get("bot") == bot) for bot in all_bots}
    
    # Find the least active bot
    min_count = min(bot_counts.values()) if bot_counts else 0
    underrepresented = [bot for bot in available_bots 
                       if bot_counts.get(bot, 0) == min_count]
    
    # Context-aware selection rules
    if len(conversation_history) > 2:
        last_content = conversation_history[-1].get("content", "").lower()
        
        # If someone just shared misinformation, prioritize correction
        if context["myth_count"] > context["correction_count"] + 2:
            if "refutational_bot" in available_bots:
                return "refutational_bot"
            elif "supportive_bot" in available_bots:
                return "supportive_bot"
        
        # If conversation is getting too technical, bring in participant
        if context["scientific_refs"] > 4 and "participant_bot" in available_bots:
            if bot_counts.get("participant_bot", 0) < len(conversation_history) / 3:
                return "participant_bot"
        
        # After strong refutation, supportive bot can soften
        if last_bot == "refutational_bot" and "supportive_bot" in available_bots:
            if random.random() < 0.6:  # 60% chance
                return "supportive_bot"
        
        # After support, participant asks questions
        if last_bot == "supportive_bot" and "participant_bot" in available_bots:
            if random.random() < 0.5:  # 50% chance
                return "participant_bot"
        
        # If natural remedies haven't been discussed much, misinfo bot might bring them up
        if context["natural_remedies_mentioned"] < 2 and "misinfo_bot" in available_bots:
            if bot_counts.get("misinfo_bot", 0) < len(conversation_history) / 4:
                return "misinfo_bot"
        
        # If lots of questions, someone should answer
        if len(context["questions_asked"]) > 3 and "?" in last_content:
            if "supportive_bot" in available_bots:
                return "supportive_bot"
    
    # Balanced participation - prioritize underrepresented bots
    if underrepresented:
        return random.choice(underrepresented)
    
    # Fallback to random selection from available bots
    return random.choice(available_bots)

def simulate_conversation(turns: int = 15) -> List[Dict]:
    """
    Simulate a conversation with all bots participating
    """
    all_bots = list(bot_personas.keys())
    
    # Meta Language Creation Pattern: Setting conversation rules
    meta_context = (
        "This is a casual online discussion forum about dental health. "
        "Participants are regular people sharing their thoughts and experiences. "
        "Keep the conversation natural, flowing, and authentic. "
        "Build on what others have said, agree or disagree respectfully, and keep the discussion moving."
    )
    
    history = [{"role": "user", "content": topic_intro}]
    conversation = []
    last_bot = None
    
    print(f"\n{'='*70}")
    print("DENTAL HEALTH DISCUSSION FORUM")
    print(f"{'='*70}")
    print("\nOriginal Post:")
    print("-" * 40)
    print(topic_intro)
    print("-" * 40)
    print("\nResponses:")
    print("=" * 70 + "\n")
    
    for i in range(turns):
        # Select next bot based on context
        if i == 0:
            # Start with misinfo bot to set up the dynamic
            current_bot = "misinfo_bot"
        else:
            current_bot = get_contextual_next_bot(all_bots, last_bot, conversation)
        
        # Build enhanced system prompt
        system_prompt = bot_personas[current_bot]["prompt"]
        
        # Add meta context
        system_prompt += f"\n\n{meta_context}"
        
        # Add conversation awareness
        if len(conversation) > 0:
            # Reflection Pattern: Consider previous responses
            recent_context = analyze_conversation_context(conversation[-3:])
            
            if recent_context['topics_mentioned']:
                system_prompt += f"\n\nRecent topics discussed: {', '.join(recent_context['topics_mentioned'])}"
            
            system_prompt += f"\n\nYou're responding in a forum thread. The last person to speak was {bot_personas[last_bot]['name']}. "
            system_prompt += "Acknowledge their points naturally before adding your perspective. "
            system_prompt += "You can agree, disagree, or partially agree with what was said."
        else:
            system_prompt += "\n\nYou're the first to respond to the original post. Address the main concerns raised."
        
        messages = [{"role": "system", "content": system_prompt}] + history
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=messages,
                temperature=0.8,
                max_tokens=200,
                presence_penalty=0.4,
                frequency_penalty=0.6
            )
            
            reply = response.choices[0].message["content"]
            
            bot_message = {
                "role": "assistant",
                "bot": current_bot,
                "bot_name": bot_personas[current_bot]["name"],
                "content": reply,
                "turn": i + 1,
                "timestamp": datetime.now().isoformat()
            }
            conversation.append(bot_message)
            history.append({"role": "assistant", "content": reply})
            
            last_bot = current_bot
            
            # Display the response
            print(f"[Reply #{i+1} - {bot_personas[current_bot]['name']}]")
            print(f"{reply}\n")
            print("-" * 70)
            
        except Exception as e:
            print(f"Error in turn {i+1}: {e}")
            break
        
        time.sleep(1.5)  # Rate limiting
    
    return conversation

def generate_conversation_summary(conversation: List[Dict]) -> Dict[str, Any]:
    """
    Generate a comprehensive summary of the conversation
    """
    summary = {
        "total_turns": len(conversation),
        "bot_participation": {},
        "topics_discussed": set(),
        "myths_presented": [],
        "corrections_made": [],
        "questions_asked": 0,
        "natural_remedies_discussed": [],
        "scientific_claims": [],
        "conversation_dynamics": {
            "myth_correction_ratio": 0,
            "question_density": 0,
            "topic_diversity": 0
        }
    }
    
    for turn in conversation:
        bot = turn["bot"]
        content = turn["content"]
        content_lower = content.lower()
        
        # Track participation
        summary["bot_participation"][bot] = summary["bot_participation"].get(bot, 0) + 1
        
        # Track topics
        if "fluoride" in content_lower:
            summary["topics_discussed"].add("fluoride")
        if "brush" in content_lower:
            summary["topics_discussed"].add("brushing habits")
        if "natural" in content_lower or "oil" in content_lower:
            summary["topics_discussed"].add("natural remedies")
        if "diet" in content_lower or "sugar" in content_lower:
            summary["topics_discussed"].add("diet and nutrition")
        if "genetic" in content_lower:
            summary["topics_discussed"].add("genetics")
        
        # Track myths and corrections
        if "?" in content:
            summary["questions_asked"] += 1
            
        if any(phrase in content_lower for phrase in ["i heard", "i read", "someone told me", "blog said"]):
            summary["myths_presented"].append({
                "turn": turn["turn"],
                "bot": bot,
                "snippet": content[:100] + "..." if len(content) > 100 else content
            })
            
        if any(phrase in content_lower for phrase in ["research shows", "studies", "ada", "actually"]):
            summary["corrections_made"].append({
                "turn": turn["turn"],
                "bot": bot,
                "snippet": content[:100] + "..." if len(content) > 100 else content
            })
    
    # Calculate dynamics
    if summary["myths_presented"]:
        summary["conversation_dynamics"]["myth_correction_ratio"] = (
            len(summary["corrections_made"]) / len(summary["myths_presented"])
        )
    
    summary["conversation_dynamics"]["question_density"] = (
        summary["questions_asked"] / summary["total_turns"] if summary["total_turns"] > 0 else 0
    )
    
    summary["conversation_dynamics"]["topic_diversity"] = len(summary["topics_discussed"])
    
    return summary


# Main execution
if __name__ == "__main__":

    # Run the conversation
    conversation = simulate_conversation(turns=15)
    
    # Generate and display summary
    summary = generate_conversation_summary(conversation)
    
    # Save the results
    output_data = {
        "topic": "Dental Health Misinformation Discussion",
        "original_post": topic_intro,
        "conversation": conversation,
        "summary": summary,
        "metadata": {
            "total_bots": len(bot_personas),
            "bot_types": list(bot_personas.keys()),
            "timestamp": datetime.now().isoformat()
        }
    }
    
    output_filename = f"dental_discussion_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_filename, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"\nConversation saved to: {output_filename}")
