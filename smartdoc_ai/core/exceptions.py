class SmartDocError(Exception):
    """Base exception for SmartDoc"""
    pass

class LLMError(SmartDocError):
    """Exception raised for errors in LLM interaction"""
    pass

class RenderError(SmartDocError):
    """Exception raised for errors in document rendering"""
    pass

class WorkflowError(SmartDocError):
    """Exception raised for errors in workflow execution"""
    pass
