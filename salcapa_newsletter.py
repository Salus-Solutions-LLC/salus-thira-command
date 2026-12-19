"""Render reviewed content to an unsent, multipart email. No recipient or transport."""
from email.message import EmailMessage
from email.policy import SMTP
from html import escape
from salcapa_discovery import load_catalog
from urllib.parse import urlsplit
from pydantic import BaseModel, ConfigDict, Field, field_validator


class Article(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    heading: str = Field(min_length=1, max_length=155)
    body: str = Field(min_length=1, max_length=3000)
    label: str = Field(default="", max_length=100)
    link: str = Field(default="", max_length=600)

    topic: str = Field(default="", max_length=120)

    @field_validator("topic")
    @classmethod
    def known_topic(cls, value):
        if value and value not in load_catalog():
            raise ValueError("Choose a published Discovery Library topic")
        return value

    @field_validator("link")
    @classmethod
    def safe(cls, s):
        if s:
            u = urlsplit(s)
            if u.scheme!="https" or not u.hostname or u.username is not None or "\\" in s or any(c.isspace() for c in s):
                raise ValueError("Public HTTPS links only")
        return s


class Issue(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    masthead: str = Field(min_length=2, max_length=110)
    preheader: str = Field(min_length=2, max_length=180)
    photo: str = Field(max_length=600)
    credit: str = Field(min_length=2, max_length=280)
    origin: str = Field(max_length=600)
    sections: list[Article] = Field(min_length=1, max_length=12)

    @field_validator("photo", "origin")
    @classmethod
    def media(cls, s):
        if not s:
            raise ValueError("Photo and credit link required")
        return Article.safe(s)


def check_envelope(msg, *, handoff=True):
    """Reject visible recipients. Drafts stay empty. Sender supplies Bcc privately."""
    if any(h in msg for h in ("To","Cc","Resent-To","Resent-Cc","Resent-Bcc","Apparently-To")):
        raise ValueError("Recipients must be blind copied.")
    if handoff and "Bcc" in msg:
        raise ValueError("Do not store lists in draft files.")
    if not handoff and not any(a.username and a.domain for h in msg.get_all("Bcc",[]) for a in h.addresses):
        raise ValueError("A blind-copy destination is required before sending.")


def render(subject, issue, day):
    safe = escape
    date_label = day.strftime("%d %B %Y") if day else "Member edition"
    if any(ord(c)<32 for c in subject):
        raise ValueError("Invalid subject")
    text = [issue.masthead, date_label, subject, issue.preheader, issue.credit, issue.origin]
    catalog = load_catalog()
    parts = []
    for i, article in enumerate(issue.sections):
        text.extend([article.heading, article.body])
        link = ""
        if article.link:
            label = article.label or "Read the source"
            text.append(label+" — "+article.link)
            link = f'<a style="color:#075c69;font-weight:bold" href="{safe(article.link)}">{safe(label)} &#8599;</a>'
        if article.topic:
            topic = catalog[article.topic]
            url, label = topic["live"], topic["content"]["title"]
            if article.link == url:
                link = ""
                text.pop()
            text.append("Discover more in the Discovery Library — " + label + "\n" + url)
            link += (f'<div style="margin-top:16px;border-top:1px solid #cbd8dc;padding-top:12px;font-size:15px">'
                     f'Discover more in the Discovery Library<br><a style="color:#075c69;font-weight:bold" '
                     f'href="{safe(url)}">{safe(label)} &#8599;</a></div>')
        body = "".join('<p style="margin:9px 0 14px">'+safe(s)+'</p>' for s in article.body.split("\n") if s.strip())
        parts.append(f"""<tr><td style="padding:22px 6%;border-top:1px solid #cbd8dc;background:{'#eef6f5' if i%2 else '#ffffff'}">
        <div style="font:bold 13px Arial;color:#08655f;letter-spacing:2px">{i+1:02d} &nbsp; / &nbsp; {len(issue.sections):02d}</div>
        <h2 style="font:bold 23px/1.2 Arial;color:#102e46;margin:8px 0">{safe(article.heading)}</h2>{body}{link}</td></tr>""")
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{safe(subject)}</title></head><body style="background:#e7edef;margin:0;padding:0">
    <div style="display:none;max-height:0;overflow:hidden">{safe(issue.preheader)}</div>
    <table role="presentation" width="100%" cellspacing="0" cellpadding="0" align="center" style="max-width:660px;margin:auto;background:white;color:#183449;font:17px/1.55 Arial,sans-serif;border-collapse:collapse">
    <tr><td style="padding:28px 6%;background:#102e46;color:white">
    <div style="font:bold 14px/1.5 Arial;letter-spacing:1px;color:#a4e6da">{safe(issue.masthead)}</div>
    <div style="font:14px Arial;margin-top:6px">{date_label}</div>
    <h1 style="font:bold 34px/1.09 Georgia;margin:20px 0 14px">{safe(subject)}</h1>{safe(issue.preheader)}</td></tr>
    <tr><td><a href="{safe(issue.origin)}"><img alt="{safe(issue.credit)}" width="660" src="{safe(issue.photo)}" style="display:block;width:100%;max-width:660px;height:auto;border:0"></a>
    <div style="padding:10px 6%;font:14px/1.45 Arial"><a style="color:#355463" href="{safe(issue.origin)}">{safe(issue.credit)}</a></div></td></tr>
    {''.join(parts)}
    <tr><td style="background:#102e46;color:white;padding:20px 6%;font:14px/1.5 Arial">{safe(issue.masthead)} &nbsp; / &nbsp; {date_label}<br>For subscription changes, reply privately to the sender.</td></tr>
    </table></body></html>"""
    text.append("For subscription changes, reply privately to the sender.")
    msg = EmailMessage(policy=SMTP)
    msg["Subject"] = subject
    msg["X-Unsent"] = "1"
    msg.set_content("\n\n".join(text))
    msg.add_alternative(html, subtype="html")
    msg["X-Distribution-Policy"] = "Bcc-only"
    check_envelope(msg)
    return html, msg.as_bytes()
