# SoundMatch

Streamlit inference app using frozen Item CF and Genre Jaccard models.
This deployment contains no raw dataset or user listening histories.

## Streamlit Community Cloud

Upload this folder's contents to a GitHub repository (a private repository
keeps the source and artifacts private). In Community Cloud choose that
repository, branch `main`, entrypoint `app.py`, and Python **3.14** under
Advanced settings. Deploy, then enable public app access in sharing settings.
Private repository authorization may need to be completed by the account owner.

Local run: `python -m pip install -r requirements.txt` then
`python -m streamlit run app.py`.

Source: Music4All. Academic project. Original dataset permission notes apply.
