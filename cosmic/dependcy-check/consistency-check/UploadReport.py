class UploadReport:
    def __init__(self):
        self.issues = []
        self.moduleName = ''
        self.branch = ''
        self.productNum = ''
        self.totalProjectJarNum = 0
        self.totalDependencyJarNum = 0
        self.vulNum = 0
        self.unKnownNum = 0
        self.criticalNum = 0
        self.highNum = 0
        self.mediumNum = 0
        self.lowNum = 0

    def __repr__(self):
        return f"<UploadReport artifactReport={self.issues} moduleName={self.moduleName} branch={self.branch} " \
               f"productNum={self.productNum} totalProjectJarNum={self.totalProjectJarNum}  totalDependencyJarNum={self.totalDependencyJarNum}  " \
               f"vulNum={self.vulNum}  unKnownNum={self.unKnownNum}  criticalNum={self.criticalNum}  highNum={self.highNum}  mediumNum={self.mediumNum}   lowNum={self.lowNum} >"