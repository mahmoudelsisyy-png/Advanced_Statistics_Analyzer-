# Advanced Statistics Analyzer

A Streamlit web GUI for manually entered statistical values. No fixed dataset is used.

## Files
- `app.py`: Streamlit interface.
- `calculators.py`: Confidence interval and hypothesis-test calculations.
- `graphs.py`: Six Matplotlib graph functions.
- `requirements.txt`: Python dependencies.

## Run locally
```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Then open the local URL printed by Streamlit (usually http://localhost:8501).

## Deploy online
1. Upload these four files to a GitHub repository.
2. Open https://share.streamlit.io/ and sign in with GitHub.
3. Create an app, select the repository and `app.py`, then deploy.

## Statistical notes
- Mean CI/test: one-sample t methods.
- Variance CI/test: chi-square methods; assume a normally distributed population.
- Proportion CI: Wilson score interval.
- Proportion test: two-sided one-proportion z-test; the app warns if expected success/failure counts under H0 are too small.
- All hypothesis tests are two-tailed.

All inputs are entered by the user. Example initial widget values are placeholders only; calculations are not run until the user presses a Calculate button.
