/system script remove [find name="update-hungary-list"]
/system script add name="update-hungary-list" policy=ftp,read,write,test source={
    :local fileName "hungary.rsc"
    :local sourceURL "https://raw.githubusercontent.com/returnG3G3/mikrotik-ip-list-updater/main/hungary.rsc"

    :do { /file remove [find name=$fileName] } on-error={}
    :do {
        /tool fetch url=$sourceURL dst-path=$fileName mode=https
        :if ([:len [/file find name=$fileName]] = 0) do={
            :error "Mirror download did not create an import file"
        }
        :if ([/file get $fileName size] < 20000) do={
            :error "Mirror import file is unexpectedly small"
        }
        /import file-name=$fileName
        /log info "Hungary address-list refresh completed from GitHub mirror"
    } on-error={
        /log error "Hungary address-list refresh failed; review fetch/import output"
    }
}

/system scheduler remove [find name="update-hungary-list"]
/system scheduler add name="update-hungary-list" interval=1d start-time=startup on-event="update-hungary-list" policy=ftp,read,write,test

/system script run update-hungary-list
