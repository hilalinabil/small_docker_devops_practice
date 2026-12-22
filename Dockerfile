FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt . 

RUN pip install --no-cache-dir -r requirements.txt

# essentially this was made like this:
#COPY . . m but this is to avoide
 
#It should be smtg like this :
#making the image light and not coppying unecessary stuff
COPY /app ./app/  

#  Create a dedicated non-root user
RUN useradd --system --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app

# Run the application without root privileges
USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
