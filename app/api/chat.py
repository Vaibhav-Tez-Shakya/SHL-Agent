# app/api/chat.py
import os
import time
from fastapi import APIRouter, HTTPException, status
from app.models.request import ChatRequest
from app.models.response import ChatResponse, Recommendation
from app.utils.logger import logger
from app.utils.gemini_client import GeminiClient
from app.rag.retriever import retriever

router = APIRouter()

@router.post(
    "/chat",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Process conversation",
    description="Process a conversation and return agent response with recommendations"
)
async def chat(request: ChatRequest):
    """
    Main chat endpoint for the conversational agent.
    
    Args:
        request: ChatRequest with conversation history
        
    Returns:
        ChatResponse: Agent reply and recommendations
    """
    start_time = time.time()
    
    try:
        logger.info(f"Received chat request with {len(request.messages)} messages")
        
        # Extract user messages
        user_messages = [msg for msg in request.messages if msg.role.value == "user"]
        last_user_message = user_messages[-1].content if user_messages else ""
        
        logger.info(f"Last user message: {last_user_message[:100]}...")
        
        # Check if we have enough context to recommend
        # At least 2 user messages OR query is specific enough (>5 words)
        has_enough_context = len(user_messages) >= 2 or len(last_user_message.split()) > 5
        
        if has_enough_context:
            # Get recommendations from catalog
            logger.info(f"Searching catalog for: {last_user_message}")
            results = retriever.hybrid_search(last_user_message, top_k=10)
            logger.info(f"Found {len(results)} results")
            
            # Format recommendations
            recommendations = []
            for result in results[:10]:
                keys = result.get('keys', [])
                test_type = keys[0][0] if keys and keys[0] else "K"
                
                recommendations.append(Recommendation(
                    name=result.get('name', 'Unknown'),
                    url=result.get('link', 'https://www.shl.com/'),
                    test_type=test_type,
                    description=result.get('description', '')[:200]
                ))
            
            # Prepare system prompt with recommendations
            if recommendations:
                rec_list = "\n".join([f"- {r.name}" for r in recommendations[:10]])
                system_prompt = f"""You are an SHL Assessment Recommendation Agent. Based on the conversation, you have found {len(recommendations)} relevant assessments.

Available assessments:
{rec_list}

Respond naturally, acknowledging what the user asked for and listing the relevant assessments.
Be conversational but concise. Focus on explaining why these assessments are relevant."""
            else:
                system_prompt = """You are an SHL Assessment Recommendation Agent. 
                No assessments were found matching the query.
                Ask clarifying questions to better understand what the user needs."""
            
            # Prepare messages for LLM
            messages_for_llm = [
                {"role": "system", "content": system_prompt},
                *[{"role": msg.role.value, "content": msg.content} for msg in request.messages]
            ]
            
            # Generate response
            try:
                response_text = GeminiClient.generate_response(messages_for_llm)
            except Exception as e:
                error_msg = str(e)
                if "quota" in error_msg.lower() or "429" in error_msg:
                    logger.warning(f"Quota error: {error_msg}")
                    # Fallback response when quota is exceeded
                    if recommendations:
                        response_text = f"I found {len(recommendations)} relevant assessments for you. However, the AI service is currently rate-limited. Here are the assessments I found:\n\n"
                        for i, rec in enumerate(recommendations[:5], 1):
                            response_text += f"{i}. {rec.name}\n"
                        response_text += f"\nYou can click on each assessment name to learn more. Please try asking again in a few moments for a more detailed explanation."
                    else:
                        response_text = "I'm currently experiencing high demand. Please try your request again in a few moments."
                else:
                    raise
            
            return ChatResponse(
                reply=response_text,
                recommendations=recommendations,
                end_of_conversation=True if recommendations else False
            )
        else:
            # Not enough context - ask clarifying questions
            logger.info("Not enough context, asking clarifying questions")
            
            system_prompt = """You are an SHL Assessment Recommendation Agent. 
            The user hasn't provided enough information yet. 
            Ask clarifying questions about:
            - What role they're hiring for
            - The seniority level (Junior, Mid, Senior)
            - What skills are important
            - Any specific assessment types they prefer
            
            Be helpful and conversational. Ask only 1-2 questions at a time."""
            
            messages_for_llm = [
                {"role": "system", "content": system_prompt},
                *[{"role": msg.role.value, "content": msg.content} for msg in request.messages]
            ]
            
            try:
                response_text = GeminiClient.generate_response(messages_for_llm)
            except Exception as e:
                error_msg = str(e)
                if "quota" in error_msg.lower() or "429" in error_msg:
                    logger.warning(f"Quota error: {error_msg}")
                    response_text = "I'm currently experiencing high demand. Could you please tell me more about the role you're hiring for, such as the job title, seniority level, and key skills required? This will help me find the right assessments for you."
                else:
                    raise
            
            return ChatResponse(
                reply=response_text,
                recommendations=[],
                end_of_conversation=False
            )
            
    except Exception as e:
        logger.error(f"Error processing chat request: {str(e)}")
        
        # Return a user-friendly error message
        error_response = ChatResponse(
            reply="I encountered an error while processing your request. Please try again or rephrase your question.",
            recommendations=[],
            end_of_conversation=False
        )
        
        # Log the error details
        logger.error(f"Full error: {str(e)}", exc_info=True)
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
    
    finally:
        # Log processing time
        elapsed_time = time.time() - start_time
        logger.info(f"Request processed in {elapsed_time:.2f} seconds")

# Additional endpoint for testing without UI
@router.get("/chat/test")
async def chat_test():
    """Test endpoint to verify chat is working"""
    return {
        "status": "ok",
        "message": "Chat endpoint is ready",
        "catalog_size": len(retriever.assessments) if retriever.assessments else 0
    }