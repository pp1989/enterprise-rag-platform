from fastapi import HTTPException, status

def global_exception_handler(request, exc):
    # Log the exception details here (you can use logging or print)
    print(f"An error occurred: {exc}", flush=True)
    
    # Return a generic error response
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="An unexpected error occurred. Please try again later."
    )
    
    