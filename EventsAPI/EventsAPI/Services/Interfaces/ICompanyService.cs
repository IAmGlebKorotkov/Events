using EventsAPI.DTOs.Companies;

namespace EventsAPI.Services.Interfaces
{
    public interface ICompanyService
    {
        Task<CompanyDto> CreateCompanyAsync(CreateCompanyDto createCompanyDto);
        Task AssignManagerToCompanyAsync(Guid companyId, Guid managerId);
        Task<List<CompanyDto>> GetAllCompaniesAsync();
        Task<CompanyDetailDto> GetCompanyDetailAsync(Guid companyId);
        Task RemoveManagerFromCompanyAsync(Guid managerId);
    }
}