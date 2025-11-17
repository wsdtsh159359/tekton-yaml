class DependencyCheckResult:
    def __init__(self):
        self.fileName = ''
        self.md5 = ''
        self.filePath = ''
        self.checkSafe = False
        self.vulnerabilityList = []
        self.score = 0.0
        self.severity = ''

    def __repr__(self):
        return f"<DependencyCheckResult file_name={self.fileName} md5={self.md5} file_path={self.filePath} " \
               f"check_safe={self.checkSafe} vulnerability_list={self.vulnerabilityList}>"


class Vulnerability:
    def __init__(self):
        self.vulnerabilityName = ''
        self.vulnerabilityType = ''
        self.vulnerabilityCwes = []
        self.cvssv2Score = ''
        self.cvssv2Severity = ''
        self.cvssv3BaseScore = ''
        self.cvssv3BaseSeverity = ''
        self.vulnerableSoftwareCpeFirstId = ''

    def __repr__(self):
        return f"<Vulnerability vulnerability_name={self.vulnerabilityName} vulnerability_type={self.vulnerabilityType} " \
               f"vulnerability_cwes={self.vulnerabilityCwes} cvssv2_score={self.cvssv2Score} " \
               f"cvssv2_severity={self.cvssv2Severity} cvssv3_base_score={self.cvssv3BaseScore} " \
               f"cvssv3_base_severity={self.cvssv3BaseSeverity} " \
               f"vulnerable_doftware_cpe_first_id={self.vulnerableSoftwareCpeFirstId}> "
