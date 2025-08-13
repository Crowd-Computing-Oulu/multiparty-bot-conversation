## Overview

This project implements a multi-agent conversational system where different AI personas engage in natural discussions about dental health topics. The system is built on prompt engineering patterns from the research paper "A Prompt Pattern Catalog to Enhance Prompt Engineering with ChatGPT" (White et al., 2023).

## Key Features

-   **Four Distinct Bot Personas**: Each with unique perspectives and communication styles
-   **Context-Aware Conversations**: Bots respond based on conversation history and dynamics
-   **Misinformation Handling**: Realistic presentation and correction of dental health myths
-   **Advanced Prompt Patterns**: Implementation of 10+ academic prompt engineering patterns
-   **Beautiful Visualization**: Interactive HTML viewer for conversation analysis

## Quick Start

### Prerequisites

```bash
pip install openai python-dotenv
```

### Setup

1. Clone the repository
2. Create a `.env` file with your OpenAI API key:

```
OPENAI_API_KEY=your_api_key_here
```

3. Run the conversation simulator:

```bash
python main.py
```

4. Open the generated JSON file in the HTML viewer

## Bot Personas

### 1. **Misinformation Bot** (Concerned Parent)

-   Shares questionable health claims from blogs and forums
-   Uses personal anecdotes and emotional appeals
-   Genuinely believes misinformation and wants to help

### 2. **Supportive Bot** (Dental Hygienist)

-   10 years of community health experience
-   Provides empathetic, evidence-based corrections
-   Offers multiple alternative approaches

### 3. **Refutational Bot** (Fact Checker)

-   Former believer turned evidence advocate
-   Cites specific studies and authoritative sources
-   Explains psychology behind misinformation

### 4. **Participant Bot** (Curious User)

-   Regular person seeking information
-   Asks clarifying questions
-   Bridges technical and lay perspectives

## Prompt Engineering Patterns Implementation

This system implements advanced prompt patterns from White et al. (2023)'s research. Here's how each pattern enhances the conversation:

### 1. **Persona Pattern** (Section III.E)

> _"The intent of this pattern is to give the LLM a 'persona' that helps it select what types of output to generate and what details to focus on."_

**Implementation**: Each bot has detailed personas beyond simple roles:

```
"Act as a friendly dental hygienist who has worked in community health for 10 years."
```

This creates consistent, believable characters with specific expertise and perspectives.

### 2. **Template Pattern** (Section III.J)

> _"The intent of the pattern is to ensure an LLM's output follows a precise template in terms of structure."_

**Implementation**: Structured response formats for each bot:

```
"Structure responses as:
1) 'I understand why you'd think that...' (validation)
2) 'What actually happens is...' (gentle correction)
3) 'Here's what I recommend...' (practical advice)"
```

### 3. **Alternative Approaches Pattern** (Section III.G)

> _"The intent of the pattern is to ensure an LLM always offers alternative ways of accomplishing a task."_

**Implementation**: Supportive bot provides multiple solutions:

```
"When correcting misinformation, always provide 2-3 alternative approaches
that are evidence-based but accessible."
```

### 4. **Cognitive Verifier Pattern** (Section III.H)

> _"The intent of the pattern is to force the LLM to always subdivide questions into additional questions that can be used to provide a better answer."_

**Implementation**: Complex topics broken into understandable parts:

```
"When explaining dental health concepts, break them into simple, understandable parts.
First acknowledge the concern, then explain the science simply, then give practical advice."
```

### 5. **Fact Check List Pattern** (Section III.I)

> _"The intent of this pattern is to ensure that the LLM outputs a list of facts that are present in the output."_

**Implementation**: Refutational bot cites specific sources:

```
"When refuting claims, always cite specific studies or authoritative sources like
the ADA (American Dental Association) or peer-reviewed research."
```

### 6. **Reflection Pattern** (Section III.N)

> _"The goal of this pattern is to ask the model to automatically explain the rationale behind given answers."_

**Implementation**: Explanations of myth psychology:

```
"After correcting misinformation, explain WHY the myth persists and what makes it appealing."
```

### 7. **Question Refinement Pattern** (Section III.F)

> _"This pattern engages the LLM in the prompt engineering process... to ensure the conversational LLM always suggests potentially better or more refined questions."_

**Implementation**: Reframing false claims as better questions:

```
"When someone makes a false claim, reframe it as a better question.
For example: 'Instead of asking if fluoride is poison, we should ask:
What are the safe levels of fluoride for dental health?'"
```

### 8. **Flipped Interaction Pattern** (Section III.D)

> _"You want the LLM to ask questions to obtain the information it needs to perform some tasks."_

**Implementation**: Question-driven engagement:

```
"Always end your response with a question to keep the conversation flowing."
```

### 9. **Context Manager Pattern** (Section III.P)

> _"The intent of this pattern is to enable users to specify or remove context for a conversation with an LLM."_

**Implementation**: Dynamic context tracking:

```python
def analyze_conversation_context(history):
    # Tracks topics, myths, corrections, questions
    # Maintains conversation coherence
```

### 10. **Meta Language Creation Pattern** (Section III.B)

> _"The intent of this pattern is to explain the semantics of this alternative language to the LLM."_

**Implementation**: Conversation rules definition:

```python
meta_context = "This is a casual online discussion forum about dental health.
Participants are regular people sharing their thoughts and experiences."
```

## Configuration

### Adjusting Conversation Parameters

```python
# Number of conversation turns
turns = 15

# Temperature for response creativity (0.0-1.0)
temperature = 0.8

# Maximum tokens per response
max_tokens = 200
```

### Customizing Bot Personas

Edit the `bot_personas` dictionary to modify:

-   Personality traits
-   Response patterns
-   Knowledge levels
-   Communication styles

## Sample Output

```json
{
  "topic": "Dental Health Misinformation Discussion",
  "conversation": [...],
  "summary": {
    "total_turns": 15,
    "topics_discussed": ["fluoride", "brushing habits", "natural remedies"],
    "myths_presented": 4,
    "corrections_made": 5,
    "questions_asked": 8
  }
}
```

## Research Foundation

This project is based on the systematic approach to prompt engineering presented in:

**White, J., Fu, Q., Hays, S., Sandborn, M., Olea, C., Gilbert, H., Elnashar, A., Spencer-Smith, J., & Schmidt, D. C. (2023).** _A Prompt Pattern Catalog to Enhance Prompt Engineering with ChatGPT._ arXiv preprint arXiv:2302.11382.
