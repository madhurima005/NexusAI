class NexusAIError(Exception):
    pass

class NotFoundError(NexusAIError):
    pass

class ConflictError(NexusAIError):
    pass

class ValidationError(NexusAIError):
    pass

class AuthenticationError(Exception):
    pass