class ConsistenceResult:
    def __init__(self):
        self.jarName = ''
        self.dependencyName = ''
        self.status = 'unknown'
        self.criticalNum = 0
        self.highNum = 0
        self.mediumNum = 0
        self.lowNum = 0

    def __repr__(self):
        return f"<ConsistenceResult jarName={self.jarName} dependencyName={self.dependencyName} status={self.status} " \
               f"criticalNum={self.criticalNum} highNum={self.highNum} " \
               f" mediumNum={self.mediumNum} lowNum={self.lowNum}>"
