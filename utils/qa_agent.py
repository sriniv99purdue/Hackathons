"""
Q&A Agent Module
RAG-based question answering system for project documentation
"""

import os
from openai import OpenAI
import numpy as np
from sentence_transformers import SentenceTransformer


class QAAgent:
    """
    RAG-based Q&A agent that answers questions about project documentation
    """

    def __init__(self, readme_text, summary_data, api_key=None):
        """
        Initialize Q&A agent with project documentation

        Args:
            readme_text (str): Full README content
            summary_data (dict): Summarized project data
            api_key (str): OpenRouter API key
        """
        self.readme_text = readme_text
        self.summary_data = summary_data
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")

        # Create context chunks
        self.chunks = self._create_chunks()

        # Initialize embeddings model for retrieval (optional - can fallback to keyword matching)
        try:
            self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
            self.use_embeddings = True
            self._create_embeddings()
        except:
            self.embedder = None
            self.use_embeddings = False

    def _create_chunks(self):
        """
        Split documentation into chunks for retrieval

        Returns:
            list: List of text chunks
        """
        chunks = []

        # Add summary as a chunk
        summary_text = f"""
Title: {self.summary_data.get('title', '')}
Tagline: {self.summary_data.get('tagline', '')}
Elevator Pitch: {self.summary_data.get('elevator', '')}
Key Points:
{chr(10).join(self.summary_data.get('bullets', []))}
        """.strip()
        chunks.append(summary_text)

        # Split README into paragraphs
        paragraphs = self.readme_text.split('\n\n')

        for para in paragraphs:
            para = para.strip()
            if len(para) > 50:  # Only include substantial paragraphs
                chunks.append(para)

        # If too many chunks, combine some
        if len(chunks) > 20:
            # Combine into larger chunks
            combined_chunks = []
            temp_chunk = ""

            for chunk in chunks:
                if len(temp_chunk) + len(chunk) < 500:
                    temp_chunk += "\n\n" + chunk
                else:
                    if temp_chunk:
                        combined_chunks.append(temp_chunk.strip())
                    temp_chunk = chunk

            if temp_chunk:
                combined_chunks.append(temp_chunk.strip())

            chunks = combined_chunks

        return chunks

    def _create_embeddings(self):
        """
        Create embeddings for all chunks
        """
        if self.use_embeddings and self.embedder:
            self.chunk_embeddings = self.embedder.encode(self.chunks)

    def _retrieve_relevant_chunks(self, question, top_k=3):
        """
        Retrieve most relevant chunks for the question

        Args:
            question (str): User question
            top_k (int): Number of chunks to retrieve

        Returns:
            list: Top relevant chunks
        """
        if self.use_embeddings and self.embedder:
            # Use semantic similarity
            question_embedding = self.embedder.encode([question])[0]

            # Calculate cosine similarity
            similarities = []
            for i, chunk_emb in enumerate(self.chunk_embeddings):
                similarity = np.dot(question_embedding, chunk_emb) / (
                    np.linalg.norm(question_embedding) * np.linalg.norm(chunk_emb)
                )
                similarities.append((i, similarity))

            # Sort by similarity
            similarities.sort(key=lambda x: x[1], reverse=True)

            # Get top k chunks
            top_indices = [idx for idx, _ in similarities[:top_k]]
            return [self.chunks[i] for i in top_indices]

        else:
            # Fallback to keyword matching
            question_lower = question.lower()
            scored_chunks = []

            for chunk in self.chunks:
                chunk_lower = chunk.lower()
                # Simple keyword matching score
                score = sum(1 for word in question_lower.split() if word in chunk_lower)
                scored_chunks.append((chunk, score))

            # Sort by score
            scored_chunks.sort(key=lambda x: x[1], reverse=True)

            return [chunk for chunk, _ in scored_chunks[:top_k]]

    def answer_question(self, question):
        """
        Answer a question about the project

        Args:
            question (str): User question

        Returns:
            dict: {"success": bool, "answer": str, "error": str}
        """
        if not self.api_key:
            return {
                "success": False,
                "answer": "",
                "error": "OpenRouter API key not provided"
            }

        try:
            # Retrieve relevant context
            relevant_chunks = self._retrieve_relevant_chunks(question)
            context = "\n\n---\n\n".join(relevant_chunks)

            # Create Q&A prompt
            system_prompt = """You are the DemoBuddy Q&A agent, an expert assistant that helps users understand project documentation.
Answer questions accurately and concisely based on the provided context.
If the answer is not in the context, say so politely."""

            user_prompt = f"""Use the context below to answer the question accurately.

CONTEXT:
{context}

QUESTION: {question}

ANSWER (be concise and helpful):"""

            # Call LLM
            client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=self.api_key
            )

            response = client.chat.completions.create(
                model="nvidia/llama-3.1-nemotron-70b-instruct",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                max_tokens=300
            )

            answer = response.choices[0].message.content.strip()

            return {
                "success": True,
                "answer": answer,
                "error": ""
            }

        except Exception as e:
            return {
                "success": False,
                "answer": "",
                "error": f"Q&A failed: {str(e)}"
            }


def create_qa_agent(readme_text, summary_data, api_key=None):
    """
    Factory function to create a Q&A agent

    Args:
        readme_text (str): README content
        summary_data (dict): Summary data
        api_key (str): OpenRouter API key

    Returns:
        QAAgent: Initialized Q&A agent
    """
    return QAAgent(readme_text, summary_data, api_key)
