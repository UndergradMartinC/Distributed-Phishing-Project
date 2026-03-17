import requests
import json



def download_phishing_data(phising_url="https://raw.githubusercontent.com/openphish/public_feed/refs/heads/main/feed.txt", output_file="phishing_urls.json"):
    raw_data = requests.get(phising_url)

    # create a text file to store the data
    filename = output_file
    try:
        with open(filename, 'w', encoding='utf-8') as json_file:
            data_to_store = []
            for line in raw_data.text.splitlines():
                phishing_url = PhishingURL(line)
                data_to_store.append(json.loads(phishing_url.to_json()))
            json.dump(data_to_store, json_file, indent=4, ensure_ascii=False)
        print(f"Data successfully stored in {filename}")
    except IOError as e:
        print(f"Error writing to file: {e}")

class PhishingURL:
    def __init__(self, url):
        self.url = url
        self.full_domain = self.extract_full_domain()
        self.tld = self.extract_tld()
        self.domains = self.extract_n_domains()
        self.path = self.extract_path()
        self.protocol = self.extract_protocol()

    def extract_full_domain(self):
        if "://" in self.url:
            return self.url.split("://")[1].split("/")[0]
        else:
            return self.url.split("/")[0]
        
    def extract_n_domains(self):
        domain_parts = self.extract_full_domain().split(".")
        return domain_parts[:-1] if len(domain_parts) > 1 else []

    def extract_protocol(self):
        if "://" in self.url:
            return self.url.split("://")[0]
        else:
            return "http"  # Default to http if no protocol is specified
    
    def extract_path(self):
        if "://" in self.url:
            return "/" + "/".join(self.url.split("://")[1].split("/")[1:])
        else:
            return "/" + "/".join(self.url.split("/")[1:])
        
    def extract_tld(self):
        domain_parts = self.full_domain.split(".")
        if len(domain_parts) > 1:
            return domain_parts[-1]
        return ""

    def __str__(self):
        information = f"Protocol: {self.protocol}\n"
        information += f"TLD: {self.tld}\n"
        for i in range(len(self.domains)):
            information += f"Domain {i+2}: {self.domains[i]}\n"
        information += f"Path: {self.path}\n"

        return information
    
    def to_json(self):
        return json.dumps({
            "protocol": self.protocol,
            "tld": self.tld,
            **{f"domain_{i+2}": self.domains[i] for i in range(len(self.domains))}, #had to look this up
            "path": self.path
        })


if __name__ == "__main__":
    download_phishing_data()