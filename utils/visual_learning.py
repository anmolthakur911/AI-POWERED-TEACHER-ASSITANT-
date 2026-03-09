"""
Visual Learning Generator
Creates diagrams and visual explanations using Mermaid syntax
"""

from typing import Dict, Any


class VisualLearning:
    """Generates visual diagrams for concepts"""
    
    @staticmethod
    def should_generate_diagram(message: str, subject: str) -> bool:
        """Determine if a diagram would be helpful"""
        diagram_keywords = [
            'process', 'cycle', 'flow', 'diagram', 'structure',
            'relationship', 'compare', 'steps', 'sequence',
            'hierarchy', 'timeline', 'chart', 'graph'
        ]
        
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in diagram_keywords)
    
    @staticmethod
    def generate_concept_diagram(concept: str, subject: str) -> str:
        """Generate a Mermaid diagram for a concept"""
        
        # Math diagrams
        if subject.lower() == 'mathematics':
            if 'pythagorean' in concept.lower():
                return """```mermaid
graph TD
    A[Right Triangle] --> B[Leg a]
    A --> C[Leg b]
    A --> D[Hypotenuse c]
    B --> E[a²]
    C --> F[b²]
    D --> G[c²]
    E --> H[a² + b² = c²]
    F --> H
    G --> H
    style H fill:#667eea,color:#fff
```"""
            elif 'equation' in concept.lower():
                return """```mermaid
graph LR
    A[Problem] --> B[Identify Variables]
    B --> C[Set up Equation]
    C --> D[Solve for x]
    D --> E[Check Answer]
    style E fill:#10b981,color:#fff
```"""
        
        # Science diagrams
        elif subject.lower() == 'science':
            if 'photosynthesis' in concept.lower():
                return """```mermaid
graph TD
    A[Sunlight ☀️] --> B[Chloroplast]
    C[Water 💧] --> B
    D[CO₂ 🌫️] --> B
    B --> E[Glucose 🍬]
    B --> F[Oxygen 💨]
    style B fill:#10b981,color:#fff
    style E fill:#f59e0b,color:#fff
```"""
            elif 'water cycle' in concept.lower():
                return """```mermaid
graph LR
    A[Ocean] -->|Evaporation| B[Water Vapor]
    B -->|Condensation| C[Clouds]
    C -->|Precipitation| D[Rain/Snow]
    D -->|Collection| A
    style A fill:#3b82f6,color:#fff
    style C fill:#94a3b8,color:#fff
```"""
        
        # Generic process diagram
        return """```mermaid
graph TD
    A[Start] --> B[Learn Concept]
    B --> C[Practice]
    C --> D{Understand?}
    D -->|Yes| E[Master! 🎉]
    D -->|No| B
    style E fill:#10b981,color:#fff
```"""
    
    @staticmethod
    def create_step_by_step_visual(steps: list) -> str:
        """Create a step-by-step visual guide"""
        mermaid = "```mermaid\ngraph TD\n"
        
        for i, step in enumerate(steps):
            node_id = chr(65 + i)  # A, B, C, etc.
            mermaid += f"    {node_id}[Step {i+1}: {step}]\n"
            if i > 0:
                prev_node = chr(65 + i - 1)
                mermaid += f"    {prev_node} --> {node_id}\n"
        
        # Highlight final step
        final_node = chr(65 + len(steps) - 1)
        mermaid += f"    style {final_node} fill:#10b981,color:#fff\n"
        mermaid += "```"
        
        return mermaid
    
    @staticmethod
    def format_visual_response(text_explanation: str, diagram: str = None) -> Dict[str, Any]:
        """Format response with both text and visual"""
        response = {
            'text': text_explanation,
            'has_visual': diagram is not None
        }
        
        if diagram:
            response['visual'] = diagram
            response['visual_type'] = 'mermaid'
        
        return response
