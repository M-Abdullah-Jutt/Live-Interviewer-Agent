# from dotenv import load_dotenv

# from livekit import agents, rtc
# from livekit.agents import AgentServer,AgentSession, Agent, room_io
# from livekit.plugins import noise_cancellation, silero, langchain, liveavatar
# from livekit.plugins.turn_detector.multilingual import MultilingualModel

# from graph import create_workflow

# load_dotenv(".env.local")

# server = AgentServer()

# class Assistant(Agent):
#     def __init__(self) -> None:
#         super().__init__(
#             instructions="""
#             "You are a professional interviewer conducting a job interview. "
#             "The LangGraph workflow will drive the conversation flow. "
#             "Simply speak the questions and responses as they come from the graph. "
#             "Be conversational, professional, and helpful throughout the interview process."
#             """
#         )

# server = AgentServer()

# @server.rtc_session()
# async def my_agent(ctx: agents.JobContext):

#     interview_workflow = create_workflow()

#     lg_llm = langchain.LLMAdapter(graph=interview_workflow)

#     session = AgentSession(
#         stt="deepgram/nova-3:multi",
#         llm=lg_llm,
#         tts="cartesia/sonic-3:9626c31c-bec5-4cca-baa8-f8ba9e84c8bc",
#         vad=silero.VAD.load(),
#         turn_detection=MultilingualModel(),
#     )

#     await session.start(
#         room=ctx.room,
#         agent=Assistant(),
#         room_options=room_io.RoomOptions(
#             audio_input=room_io.AudioInputOptions(
#                 noise_cancellation=lambda params: noise_cancellation.BVCTelephony() if params.participant.kind == rtc.ParticipantKind.PARTICIPANT_KIND_SIP else noise_cancellation.BVC(),
#             ),
#         ),
#     )

#     await session.generate_reply(
#         instructions="Greet the user and offer your assistance."
#     )


# if __name__ == "__main__":
#     agents.cli.run_app(server)

from dotenv import load_dotenv
import os
from livekit import agents, rtc
from livekit.agents import (
    AgentServer,
    AgentSession,
    Agent,
    room_io,
)
from livekit.plugins import noise_cancellation, silero, langchain,liveavatar
from livekit.plugins.turn_detector.multilingual import MultilingualModel

from graph import create_workflow

load_dotenv(".env.local")

server = AgentServer()


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""
            You are a professional interviewer conducting a job interview.
            The LangGraph workflow will drive the conversation flow.
            Speak clearly, professionally, and conversationally.
            """
        )


@server.rtc_session()
async def my_agent(ctx: agents.JobContext):

    # 1️⃣ Create LangGraph workflow
    interview_workflow = create_workflow()
    lg_llm = langchain.LLMAdapter(graph=interview_workflow)

    # 2️⃣ Create Agent Session (audio brain)
    session = AgentSession(
        stt="deepgram/nova-3:multi",
        llm=lg_llm,
        tts="cartesia/sonic-3:9626c31c-bec5-4cca-baa8-f8ba9e84c8bc",
        vad=silero.VAD.load(),
        turn_detection=MultilingualModel(),
    )

    # 3️⃣ Create LiveAvatar session
    avatar = liveavatar.AvatarSession(
        avatar_id=os.getenv("LIVEAVATAR_AVATAR_ID"),  # from LiveAvatar dashboard
    )

    # 4️⃣ Start avatar FIRST (so it can subscribe to audio)
    await avatar.start(session, ctx.room)


    # 5️⃣ Start agent session
    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=lambda params:
                    noise_cancellation.BVCTelephony()
                    if params.participant.kind
                    == rtc.ParticipantKind.PARTICIPANT_KIND_SIP
                    else noise_cancellation.BVC(),
            ),
        ),
    )

    # 6️⃣ Initial greeting
    await session.generate_reply(
        instructions="Greet the candidate and introduce yourself as the interviewer."
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
