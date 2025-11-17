class ArtifactReport:
    def __init__(self):
        self.artifactName = ''
        self.status = ''
        self.md5 = ''
        self.criticalVulNum = 0
        self.highVulNum = 0
        self.mediumVulNum = 0
        self.lowVulNum = 0

    def __repr__(self):
        return f"<ArtifactReport artifactName={self.artifactName} status={self.status} md5={self.md5} " \
               f"criticalVulNum={self.criticalVulNum} highVulNum={self.highVulNum} " \
               f" mediumVulNum={self.mediumVulNum} lowVulNum={self.lowVulNum}>"





