"""Only temporary synthetic color and silence. No network or user recordings."""
import hashlib
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import salcapa_flywheel_transcript as speech

from salcapa_flywheel_media import (
    command, export, fingerprint, inputs, inspect_movie, segment, validate_captions)
from salcapa_flywheel_run import WaitFor


class MediaTest(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.src = Path(d.name).resolve()
        self.out = self.src / "output"
        self.out.mkdir()
        self.cap = self.src/"interview.srt"
        self.cap.write_text("1\n00:00:00,000 --> 00:00:01,000\nSilent sample\n\n"
                            "2\n00:00:01,200 --> 00:00:02,000\nEnd sample\n", encoding="utf8")
        self.movie = self.src/"interview.mp4"
        self.movie.write_bytes(b"Not real media")
        self.ref = dict(start_ms=1000,end_ms=3000,movie=fingerprint(self.movie),captions=fingerprint(self.cap))

    def test_unapproved_source(self):
        with self.assertRaises(WaitFor):
            inputs(self.src,"panel",self.ref)
        with self.assertRaises(WaitFor):
            inputs(self.src,"../outside",self.ref)
        self.movie.write_bytes(b"Source changed")
        with self.assertRaises(WaitFor):
            inputs(self.src,"interview",self.ref)

    def test_bad_timing(self):
        with self.assertRaises(WaitFor):
            validate_captions(self.cap.read_text("utf8"),1800)
        with self.assertRaises(WaitFor):
            validate_captions(self.cap.read_text("utf8").replace("01,200","00,800"),2200)
        for start,end in ((-1,1),(0,True),(1.0,3000),(0,999),(0,5500000)):
            with self.assertRaises(WaitFor):
                segment(dict(start_ms=start,end_ms=end))

    def test_early_stop(self):
        with self.assertRaises(WaitFor):
            export(self.src,self.out,"interview",self.ref,lambda:False)
        self.assertFalse(list(self.out.iterdir()))

    def synthetic(self):
        if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
            self.skipTest("Real media test needs the release media utilities.")
        command("ffmpeg",["-nostdin","-y","-f","lavfi","-i","color=c=navy:s=320x180:r=25:d=4",
            "-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-shortest","-t","4","-c:v","libx264",
            "-threads","1","-pix_fmt","yuv420p","-c:a","aac","-metadata","title=private test title",
            "interview.mp4"],self.src,30)
        self.ref["movie"]=fingerprint(self.movie)
        return self.movie

    def test_silent_derivative(self):
        self.synthetic()
        result = export(self.src,self.out,"interview",self.ref,lambda:True)
        output = self.out/(result["sha256"]+".mp4")
        self.assertEqual(hashlib.sha256(output.read_bytes()).hexdigest(),result["sha256"])
        self.assertEqual(fingerprint(self.movie),self.ref["movie"])
        self.assertNotIn(b"private test title",output.read_bytes())
        self.assertTrue(1950<=result["duration_ms"]<=2100)
        self.assertEqual(len(list(self.out.iterdir())),2)
        track = self.out/(result["audio"]+".mp3")
        self.assertEqual(fingerprint(track),result["audio"])
        self.assertNotIn(b"private test title",track.read_bytes())
        self.assertEqual(len(inspect_movie(self.out,output.name)[1]),3)
        self.cap.write_text("A different caption.",encoding="utf8")
        with self.assertRaises(WaitFor):
            export(self.src,self.out,"interview",self.ref,lambda:True)

    def test_caption_timing_and_limits(self):
        self.assertEqual(speech.stamp(3723123),"01:02:03,123")
        header="[English spoken-word transcript — Derived — Unverified]\n"
        text="[0.000–0.450 seconds] First\n[0.460–1.000 seconds] Last"
        self.assertEqual(speech.cues(header+text+"\n[Processing limitations]\nEnd",10000,1000),
                         [(10000,10450,"First"),(10460,11000,"Last")])
        for bad in [text.replace("0.460","0.449"),text.replace("1.000","1.001"),text.replace("0.450","0.000"),
                    "",header,"No times",text.replace("Last","<a>"),text.replace("First","a"*180)]:
            with self.assertRaises(WaitFor):
                speech.cues(bad,0,1000)

    def test_caption_draft_requires_screened_media_and_individual_permissions(self):
        src=dict(self.ref,step="interview",language="en",rights=True,privacy=True,participant_permissions=True,
                 screened=True,editing_rights=True,transcribe=True,reuse=True)
        for key in ("rights","privacy","participant_permissions","screened","editing_rights","transcribe","reuse"):
            with self.assertRaises(WaitFor),patch.object(speech,"inspect_movie",side_effect=AssertionError):
                speech.prepare(self.src,self.out,"interview",{**src,key:False},lambda:True)
        for change in (dict(step="panel"),dict(language="es"),dict(movie="f"*64)):
            with self.assertRaises(WaitFor),patch.object(speech,"inspect_movie",side_effect=AssertionError):
                speech.prepare(self.src,self.out,"interview",{**src,**change},lambda:True)
        self.assertFalse(list(self.out.iterdir()))
        self.synthetic()
        src["movie"]=self.ref["movie"]
        self.cap.write_bytes(b"Preserve any existing review")
        def recognition(wav):
            self.assertEqual(wav.read_bytes()[:4],b"RIFF")
            self.assertGreater(wav.stat().st_size,60000)
            return "[English spoken-word transcript — Derived — Unverified]\n[0.000–1.000 seconds] Sample only","a"*64
        with patch.object(speech,"speech",side_effect=recognition):
            info=speech.prepare(self.src,self.out,"interview",src,lambda:True)
            self.assertEqual(speech.prepare(self.src,self.out,"interview",src,lambda:True),info)
        draft=self.out/(info["draft"]+".draft.srt")
        self.assertEqual(draft.read_text("utf8"),"1\n00:00:00,000 --> 00:00:01,000\nSample only\n")
        self.assertEqual(fingerprint(draft),info["draft"])
        self.assertEqual(info["recording"],fingerprint(self.movie))
        self.assertEqual(self.cap.read_bytes(),b"Preserve any existing review")
        self.assertEqual(list(self.out.iterdir()),[draft])
