from app.schemas.ai import ProviderRequest


class ConceptAgent:
    async def frame_project(self, idea: str) -> dict:
        return {
            "title": self._title(idea),
            "building_type": "architectural concept",
            "atmosphere": "premium, thoughtful, competition-ready",
        }

    def _title(self, idea: str) -> str:
        words = idea.strip().split()
        return " ".join(words[:8]).title() if words else "Untitled Concept"


class CriticAgent:
    async def review(self, request: ProviderRequest) -> str:
        prompt = request.prompt or request.idea
        return (
            "Strengths:\n"
            "- Strong concept potential if the inspiration becomes spatial, not decorative.\n"
            "- Clear opportunity for expressive massing and material storytelling.\n\n"
            "Weaknesses:\n"
            "- Circulation, structure, and program may become secondary if the form is over-prioritized.\n"
            "- The concept needs environmental logic to avoid becoming a purely visual gesture.\n\n"
            "Suggestions:\n"
            "- Define one primary organizing rule for massing and section.\n"
            "- Connect material transitions to program and movement.\n"
            "- Produce zoning, circulation, and environmental diagrams before final rendering.\n\n"
            f"Reviewed prompt: {prompt}"
        )


class PresentationAgent:
    async def create_texts(self, request: ProviderRequest) -> str:
        idea = request.idea
        prompt = request.prompt or idea
        return (
            "Project Title:\n"
            f"{idea.strip().title()[:80]}\n\n"
            "Concept Statement:\n"
            "The project transforms an initial inspiration into a spatial system of form, light, material, and movement.\n\n"
            "Design Philosophy:\n"
            "Architecture is treated as a process of translation: image becomes mass, mass becomes space, and space becomes experience.\n\n"
            "Short Description:\n"
            "A refined architectural concept developed through atmosphere, material clarity, environmental response, and diagrammatic logic.\n\n"
            "Jury Explanation:\n"
            "The design begins from a clear conceptual reference and tests it through program, circulation, structure, and climate strategy. "
            "Its value comes from making the concept legible at every scale, from urban presence to interior experience.\n\n"
            f"Working Prompt:\n{prompt}"
        )


class DesignProcessAgent:
    async def generate(self, request: ProviderRequest) -> str:
        return (
            "1. Inspiration: Identify the strongest visual, cultural, environmental, or spatial source.\n"
            "2. Concept: Convert the source into one architectural rule.\n"
            "3. Form Development: Test massing, voids, layers, terraces, and orientation.\n"
            "4. Materials: Select materials that reinforce the concept and age well.\n"
            "5. Environmental Strategy: Shape sun, wind, shade, water, and landscape into the proposal.\n"
            "6. Spatial Logic: Organize arrival, public spaces, private zones, services, and circulation.\n"
            "7. Final Design: Refine the image, diagrams, narrative, and presentation as one coherent system."
        )

