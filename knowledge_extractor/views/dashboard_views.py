from typing import Optional

from utils.db_utils import db
from core.text_analyser import TextAnalyser
from models.dashboard_models import SearchInputResponse, AnalyzeInputResponse
from configuration.config import logger, BATCH_SIZE

class DashboardViews:
    def __init__(self):
        self.text_analyser = TextAnalyser()

    async def search_input(self, topic: Optional[str] = None, keyword: Optional[str] = None) -> SearchInputResponse:
        """
        Search for text analysis records by topic or keyword.
        
        Args:
            topic: Topic to search for in the topics array
            keyword: Keyword to search for in title, summary, or input text
            
        Returns:
            SearchInputResponse with matching records
        """
        try:
            # Validate that at least one search parameter is provided
            if not topic and not keyword:
                return SearchInputResponse(
                    status="error",
                    message="At least one search parameter (topic or keyword) must be provided",
                    data={}
                )
            
            # Search the database
            results = await db.search_by_topic_or_keyword(topic=topic, keyword=keyword)
            
            # Convert results to dictionaries
            search_results = []
            for record in results:
                search_results.append(record.to_dict())
            
            # Prepare response
            search_info = {
                "search_criteria": {
                    "topic": topic,
                    "keyword": keyword
                },
                "total_results": len(search_results),
                "results": search_results
            }
            
            message = f"Found {len(search_results)} matching record(s)"
            if topic and keyword:
                message += f" for topic '{topic}' and keyword '{keyword}'"
            elif topic:
                message += f" for topic '{topic}'"
            elif keyword:
                message += f" for keyword '{keyword}'"
            
            return SearchInputResponse(
                status="success",
                message=message,
                data=search_info
            )
            
        except Exception as e:
            logger.error(f"Error in search_input: {str(e)}")
            return SearchInputResponse(
                status="error",
                message=f"Search failed: {str(e)}",
                data={}
            )

    async def get_all_analyses(self, limit: int = 50, offset: int = 0) -> SearchInputResponse:
        """
        Get all text analysis records with pagination.
        
        Args:
            limit: Maximum number of records to return
            offset: Number of records to skip
            
        Returns:
            SearchInputResponse with all records
        """
        try:
            # Get all records from database
            results = await db.get_all(limit=limit, offset=offset)
            
            # Convert results to dictionaries
            all_results = []
            for record in results:
                all_results.append(record.to_dict())
            
            # Get total count for pagination info
            total_count = await db.count()
            
            # Prepare response
            response_data = {
                "pagination": {
                    "limit": limit,
                    "offset": offset,
                    "total_count": total_count,
                    "returned_count": len(all_results)
                },
                "total_results": len(all_results),
                "results": all_results
            }
            
            message = f"Retrieved {len(all_results)} analysis record(s)"
            if total_count > len(all_results):
                message += f" (showing {offset + 1}-{offset + len(all_results)} of {total_count} total)"
            
            return SearchInputResponse(
                status="success",
                message=message,
                data=response_data
            )
            
        except Exception as e:
            logger.error(f"Error in get_all_analyses: {str(e)}")
            return SearchInputResponse(
                status="error",
                message=f"Failed to retrieve analyses: {str(e)}",
                data={}
            )

    async def analyze_input(self, request, provider: str, model: str) -> AnalyzeInputResponse:
        """
        Analyze input text list in batches and store results in database.
        
        Args:
            request: Request containing list of texts to analyze
            provider: AI provider to use for analysis
            model: Model to use for analysis
            
        Returns:
            AnalyzeInputResponse with analysis results
        """
        try:
            import asyncio
            
            analysis_results = []
            failed_analyses = []
            total_texts = len(request.text)
            
            logger.info(f"Starting batch analysis of {total_texts} texts with batch size {BATCH_SIZE}")
            
            # Process texts in batches
            for i in range(0, total_texts, BATCH_SIZE):
                batch_texts = request.text[i:i + BATCH_SIZE]
                batch_number = (i // BATCH_SIZE) + 1
                total_batches = (total_texts + BATCH_SIZE - 1) // BATCH_SIZE
                
                logger.info(f"Processing batch {batch_number}/{total_batches} ({len(batch_texts)} texts) with batch size {BATCH_SIZE}")
                
                # Create tasks for concurrent processing within the batch
                batch_tasks = []
                for text_index, text in enumerate(batch_texts):
                    global_index = i + text_index
                    task = self._analyze_single_text(text, provider, model, global_index)
                    batch_tasks.append(task)
                
                # Execute batch concurrently
                batch_results = await asyncio.gather(*batch_tasks, return_exceptions=True)
                
                # Process batch results
                for result in batch_results:
                    if isinstance(result, Exception):
                        logger.error(f"Batch processing error: {str(result)}")
                        failed_analyses.append(str(result))
                    elif result:
                        analysis_results.append(result)
            
            # Prepare response
            success_count = len(analysis_results)
            failure_count = len(failed_analyses)
            
            if success_count > 0:
                status = "success" if failure_count == 0 else "partial_success"
                message = f"Successfully analyzed and stored {success_count}/{total_texts} text(s)"
                if failure_count > 0:
                    message += f" ({failure_count} failed)"
            else:
                status = "error"
                message = f"Failed to analyze all {total_texts} text(s)"
            
            return AnalyzeInputResponse(
                status=status,
                message=message,
                data={
                    "total_requested": total_texts,
                    "total_analyzed": success_count,
                    "total_failed": failure_count,
                    "results": analysis_results,
                    "errors": failed_analyses if failed_analyses else None
                }
            )
            
        except Exception as e:
            logger.error(f"Error in analyze_input: {str(e)}")
            return AnalyzeInputResponse(
                status="error",
                message=f"Batch analysis failed: {str(e)}",
                data={}
            )
    
    async def _analyze_single_text(self, text: str, provider: str, model: str, index: int) -> dict:
        """
        Analyze a single text and store in database.
        
        Args:
            text: Text to analyze
            provider: AI provider to use
            model: Model to use
            index: Index of the text in the original list
            
        Returns:
            Dictionary representation of stored record or None if failed
        """
        try:
            # Extract metadata and keywords using text analyzer
            analysis_result = await self.text_analyser.analyze(
                text=text, 
                provider=provider, 
                model=model
            )
            text_analysis = analysis_result.get('metadata', {})
            keywords_data = analysis_result.get('keywords', [])
            
            # Generate title if not provided
            title = text_analysis.get('title')
            if not title:
                # Use first 50 characters as title if no title is generated
                title = text[:50] + "..." if len(text) > 50 else text
                title = f"Analysis #{index + 1}: {title}"
            
            # Convert keywords data to list of strings (just the words, not counts)
            keywords_list = [keyword[0] for keyword in keywords_data] if keywords_data else []
            
            # Store in database
            stored_record = await db.create(
                title=title,
                input_text=text,
                topics=text_analysis.get('topics', []),
                keywords=keywords_list,
                summary=text_analysis.get('summary', ''),
                sentiment=text_analysis.get('sentiment', ''),
                sentiment_score=text_analysis.get('sentiment_score', '')
            )
            
            if stored_record:
                result = stored_record.to_dict()
                result['original_index'] = index  # Track original position
                logger.info(f"Successfully analyzed text #{index + 1} (ID: {stored_record.id})")
                return result
            else:
                logger.error(f"Failed to store analysis result for text #{index + 1}")
                return None
                
        except Exception as e:
            logger.error(f"Error analyzing text #{index + 1}: {str(e)}")
            raise e